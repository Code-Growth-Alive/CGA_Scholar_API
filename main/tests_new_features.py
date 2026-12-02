from datetime import date
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from rest_framework.test import APIClient

from academic.models import Class, Direction, Student
from fees.models import FeeItem
from main.tests_api import full_access_role
from saas.models import Plan, School, SchoolYear, User, UserSchoolMembership
from treasury.models import Allocation, CashBox, Transaction
from treasury.services import default_school_fee_rule


class NewFeatureBase(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.school = School.objects.create(name="École Test")
        self.other_school = School.objects.create(name="École Autre")
        default_school_fee_rule(self.school)
        self.director = User.objects.create_user(
            "dir", password="secret123", role=full_access_role()
        )
        self.cashier = User.objects.create_user(
            "cash", password="secret123", role=User.Role.CASHIER
        )
        UserSchoolMembership.objects.create(
            user=self.director, school=self.school, is_primary=True
        )
        UserSchoolMembership.objects.create(
            user=self.cashier, school=self.school, is_primary=True
        )
        self.year = SchoolYear.objects.create(
            school=self.school,
            name="2026-2027",
            start_date=date(2026, 9, 1),
            end_date=date(2027, 6, 30),
        )
        self.direction = Direction.objects.create(
            school=self.school, code=Direction.Code.PRIMARY, name="Primaire"
        )
        self.student = Student.objects.create_user("elv", "elv@example.test", school=self.school)
        self.item = FeeItem.objects.create(
            school=self.school, created_by=self.director, label="Scolarité"
        )
        self.box = CashBox.objects.create(
            school=self.school,
            created_by=self.director,
            code="P",
            label="Caisse principale",
            direction=self.direction,
            cashier=self.cashier,
        )
        UserSchoolMembership.objects.filter(
            user=self.cashier, school=self.school
        ).update(cash_box=self.box)

    def login(self, username="dir"):
        user = self.director if username == "dir" else self.cashier
        self.client.force_authenticate(user=user)


class FinanceTests(NewFeatureBase):
    def test_allocation_and_idempotency_and_reversal(self):
        self.login("cash")
        payload = {
            "school": self.school.id,
            "cash_box": self.box.id,
            "type": "STUDENT_PAYMENT",
            "amount": "100.00",
            "currency": "USD",
            "student": self.student.id,
            "fee_item": self.item.id,
        }
        response = self.client.post(
            "/api/transactions/", payload, format="json", HTTP_IDEMPOTENCY_KEY="lot-1"
        )
        self.assertEqual(response.status_code, 201, response.content)
        transaction = Transaction.objects.get(pk=response.data["id"])
        allocations = Allocation.objects.filter(source=transaction)
        self.assertEqual(allocations.count(), 2)
        amounts = dict(allocations.values_list("bucket", "amount"))
        self.assertEqual(amounts["PERSONNEL"], Decimal("60.00"))
        self.assertEqual(amounts["OPERATIONS"], Decimal("40.00"))

        retry = self.client.post(
            "/api/transactions/", payload, format="json", HTTP_IDEMPOTENCY_KEY="lot-1"
        )
        self.assertEqual(retry.status_code, 201, retry.content)
        self.assertEqual(retry.data["id"], transaction.id)
        self.assertEqual(Transaction.objects.count(), 1)
        self.assertEqual(Allocation.objects.count(), 2)

        self.login("dir")
        reversal = self.client.post(
            f"/api/transactions/{transaction.id}/reverse/", {"reason": "Erreur de saisie"},
            format="json",
        )
        self.assertEqual(reversal.status_code, 200, reversal.content)
        transaction.refresh_from_db()
        self.assertEqual(transaction.status, Transaction.Status.REVERSED)
        self.assertEqual(
            Allocation.objects.filter(source=transaction, is_reversal=True).count(), 2
        )
        self.assertTrue(
            Allocation.objects.filter(source=transaction, status=Allocation.Status.REVERSED).exists()
        )

    def test_revenue_report_reconciles(self):
        self.login("cash")
        response = self.client.post(
            "/api/transactions/",
            {
                "school": self.school.id,
                "cash_box": self.box.id,
                "type": "STUDENT_PAYMENT",
                "amount": "100.00",
                "currency": "USD",
                "student": self.student.id,
                "fee_item": self.item.id,
            },
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        self.login("dir")
        report = self.client.get("/api/finance/revenue-allocation/")
        self.assertEqual(report.status_code, 200, report.content)
        self.assertEqual(
            report.data["reconciliation"]["allocated"], Decimal("100.00")
        )
        self.assertTrue(report.data["reconciliation"]["allocation_within_collected"])


class RbacTests(NewFeatureBase):
    def test_cashier_cannot_configure_fees_or_create_box(self):
        self.login("cash")
        fee = self.client.post(
            "/api/fee-items/", {"school": self.school.id, "label": "Interdit"}, format="json"
        )
        self.assertEqual(fee.status_code, 403, fee.content)
        box = self.client.post(
            "/api/cash-boxes/",
            {"school": self.school.id, "code": "X", "label": "X", "direction": self.direction.id},
            format="json",
        )
        self.assertEqual(box.status_code, 403, box.content)
        lookup = self.client.get("/api/cashier/students/")
        self.assertEqual(lookup.status_code, 200, lookup.content)

    def test_cannot_access_other_school(self):
        other_student = Student.objects.create_user(
            "autre", "autre@example.test", school=self.other_school
        )
        self.login("dir")
        response = self.client.get("/api/students/", {"school": self.other_school.id})
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.data["count"], 0)
        detail = self.client.get(f"/api/students/{other_student.id}/")
        self.assertEqual(detail.status_code, 404, detail.content)

    def test_security_headers_present(self):
        response = self.client.get("/api/me/")
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response["X-Content-Type-Options"], "nosniff")
        self.assertEqual(response["X-Frame-Options"], "DENY")
        self.assertIn("Permissions-Policy", response)


class SyncTests(NewFeatureBase):
    def test_upload_is_idempotent_and_download_returns_changes(self):
        self.login("dir")
        device = self.client.post(
            "/api/sync/devices/", {"label": "Tablette 1"}, format="json"
        )
        self.assertEqual(device.status_code, 201, device.content)
        change = {
            "client_uuid": "uuid-student-1",
            "entity": "student",
            "operation": "create",
            "payload": {
                "username": "hors-ligne",
                "first_name": "Hors",
                "last_name": "Ligne",
            },
        }
        batch = self.client.post(
            "/api/sync/upload/",
            {"batch_id": "batch-1", "changes": [change]},
            format="json",
        )
        self.assertEqual(batch.status_code, 201, batch.content)
        self.assertEqual(batch.data["summary"]["APPLIED"], 1)
        self.assertTrue(Student.objects.filter(username="hors-ligne").exists())

        retry = self.client.post(
            "/api/sync/upload/",
            {"batch_id": "batch-1", "changes": [change]},
            format="json",
        )
        self.assertEqual(retry.status_code, 200, retry.content)
        self.assertEqual(retry.data["batch_id"], "batch-1")

        changes = self.client.get("/api/sync/changes/", {"since": 0})
        self.assertEqual(changes.status_code, 200, changes.content)
        self.assertTrue(any(item["entity"] == "student" for item in changes.data["changes"]))

    def test_synced_payment_waits_for_approval_before_allocation(self):
        self.login("dir")
        change = {
            "client_uuid": "uuid-payment-1",
            "entity": "transaction",
            "operation": "create",
            "payload": {
                "cash_box": self.box.id,
                "student": self.student.id,
                "fee_item": self.item.id,
                "amount": "100.00",
                "currency": "USD",
            },
        }
        response = self.client.post(
            "/api/sync/upload/",
            {"batch_id": "batch-payment-1", "changes": [change]},
            format="json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.data["summary"]["APPLIED"], 1)

        synced_transaction = Transaction.objects.get(
            pk=response.data["records"][0]["entity_id"]
        )
        self.assertRegex(synced_transaction.number, r"^REC-P-\d{4}-\d{6}$")
        self.assertEqual(
            synced_transaction.status, Transaction.Status.PENDING_APPROVAL
        )
        self.assertFalse(Allocation.objects.filter(source=synced_transaction).exists())

        approved = self.client.post(
            f"/api/transactions/{synced_transaction.pk}/approve/"
        )
        self.assertEqual(approved.status_code, 200, approved.content)
        self.assertEqual(
            Transaction.objects.get(pk=synced_transaction.pk).status,
            Transaction.Status.POSTED,
        )
        self.assertEqual(Allocation.objects.filter(source=synced_transaction).count(), 2)


class BulkImportTests(NewFeatureBase):
    def test_csv_preview_commit_and_history(self):
        self.login("dir")
        csv = (
            "username,first_name,last_name\n"
            "import1,Jean,Dupont\n"
            "import2,,Invalide\n"
        )
        upload = self.client.post(
            "/api/bulk/imports/",
            {
                "kind": "students",
                "file": SimpleUploadedFile("students.csv", csv.encode(), content_type="text/csv"),
            },
            format="multipart",
        )
        self.assertEqual(upload.status_code, 201, upload.content)
        job_id = upload.data["id"]
        self.assertEqual(upload.data["summary"]["VALID"], 1)
        self.assertEqual(upload.data["summary"]["ERROR"], 1)

        commit = self.client.post(f"/api/bulk/imports/{job_id}/commit/")
        self.assertEqual(commit.status_code, 200, commit.content)
        self.assertEqual(commit.data["status"], "PARTIAL")
        self.assertTrue(Student.objects.filter(username="import1").exists())
        self.assertFalse(Student.objects.filter(username="import2").exists())

        history = self.client.get("/api/bulk/imports/")
        self.assertEqual(history.status_code, 200, history.content)
        self.assertTrue(any(item["id"] == job_id for item in history.data))


class PlatformTests(NewFeatureBase):
    def test_public_and_super_admin_endpoints(self):
        public = APIClient().get("/api/public/plans/")
        self.assertEqual(public.status_code, 200, public.content)

        self.login("dir")
        forbidden = self.client.get("/api/platform/overview/")
        self.assertEqual(forbidden.status_code, 403, forbidden.content)

        self.client.credentials()
        admin = User.objects.create_superuser("admin", "a@x.com", "secret123")
        self.client.force_authenticate(user=admin)
        overview = self.client.get("/api/platform/overview/")
        self.assertEqual(overview.status_code, 200, overview.content)
        created = self.client.post(
            f"/api/platform/schools/{self.school.id}/promoter/",
            {"username": "prom", "password": "secret123"},
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.content)
        self.assertTrue(
            User.objects.filter(username="prom", role=User.Role.PROMOTER).exists()
        )
        self.assertEqual(Plan.objects.count(), 0)


class MultiSchoolTests(NewFeatureBase):
    def setUp(self):
        super().setUp()
        self.school.owner = self.director
        self.school.save(update_fields=["owner"])
        self.other_school.owner = self.director
        self.other_school.save(update_fields=["owner"])
        UserSchoolMembership.objects.create(
            user=self.director,
            school=self.other_school,
            role=self.director.role,
            is_primary=False,
        )

    def test_active_school_switch_session_header_and_reset(self):
        self.login()
        me = self.client.get("/api/me/")
        self.assertEqual(me.status_code, 200, me.content)
        self.assertEqual(me.data["active_school"]["id"], self.school.id)
        self.assertEqual(len(me.data["schools"]), 2)

        switched = self.client.post(
            "/api/me/active-school/", {"school": self.other_school.id}, format="json"
        )
        self.assertEqual(switched.status_code, 200, switched.content)
        self.assertEqual(switched.data["active_school"]["id"], self.other_school.id)

        remembered = self.client.get("/api/me/")
        self.assertEqual(remembered.data["active_school"]["id"], self.other_school.id)

        overridden = self.client.get("/api/me/", HTTP_X_SCHOOL_ID=self.school.id)
        self.assertEqual(overridden.status_code, 200, overridden.content)
        self.assertEqual(overridden.data["active_school"]["id"], self.school.id)

        query_overridden = self.client.get(
            "/api/me/", {"active_school": self.school.id}
        )
        self.assertEqual(query_overridden.data["active_school"]["id"], self.school.id)

        filtered = self.client.get("/api/students/", {"school": self.other_school.id})
        self.assertEqual(filtered.status_code, 200, filtered.content)
        self.assertEqual(filtered.data["count"], 0)

        restricted = School.objects.create(name="École Fermée", is_active=False)
        denied = self.client.get("/api/me/", HTTP_X_SCHOOL_ID=restricted.id)
        self.assertEqual(denied.status_code, 403, denied.content)

        reset = self.client.delete("/api/me/active-school/")
        self.assertEqual(reset.status_code, 200, reset.content)
        self.assertEqual(reset.data["user"]["active_school"]["id"], self.school.id)

    def test_create_without_school_uses_selected_school(self):
        self.login()
        response = self.client.post(
            "/api/students/",
            {
                "username": "selected-school-student",
                "first_name": "Aline",
                "last_name": "Test",
            },
            format="json",
            HTTP_X_SCHOOL_ID=self.other_school.id,
        )
        self.assertEqual(response.status_code, 201, response.content)
        student = Student.objects.get(username="selected-school-student")
        self.assertEqual(student.school_id, self.other_school.id)

    def test_owner_manages_memberships_without_escalation(self):
        self.login()
        teacher = User.objects.create_user(
            "teacher", password="secret123", role=User.Role.SUPERVISOR
        )
        url = f"/api/schools/{self.school.id}/memberships/"
        created = self.client.post(
            url,
            {"user": teacher.id, "role": User.Role.SUPERVISOR, "is_primary": False},
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.content)
        self.assertEqual(created.data["role"], User.Role.SUPERVISOR)

        detail = f"{url}{created.data['id']}/"
        no_box = self.client.patch(
            detail, {"role": User.Role.CASHIER}, format="json"
        )
        self.assertEqual(no_box.status_code, 400, no_box.content)
        with_box = self.client.patch(
            detail, {"role": User.Role.CASHIER, "cash_box": self.box.id}, format="json"
        )
        self.assertEqual(with_box.status_code, 200, with_box.content)

        escalation = self.client.post(
            url,
            {
                "user": User.objects.create_user("other", password="secret123").id,
                "role": User.Role.CGA_ADMIN,
            },
            format="json",
        )
        self.assertEqual(escalation.status_code, 400, escalation.content)

        admin = User.objects.create_superuser("root2", "root2@x.com", "secret123")
        admin_target = self.client.post(
            url, {"user": admin.id, "role": User.Role.SUPERVISOR}, format="json"
        )
        self.assertEqual(admin_target.status_code, 400, admin_target.content)

        own_membership = UserSchoolMembership.objects.get(
            user=self.director, school=self.school
        )
        self_delete = self.client.delete(
            f"{url}{own_membership.id}/"
        )
        self.assertEqual(self_delete.status_code, 403, self_delete.content)

        outsider = User.objects.create_user(
            "outsider", password="secret123", role=User.Role.DIRECTOR
        )
        self.client.force_authenticate(user=outsider)
        forbidden = self.client.get(url)
        self.assertEqual(forbidden.status_code, 403, forbidden.content)

    def test_super_admin_lists_and_assigns_owners(self):
        admin = User.objects.create_superuser("root", "root@x.com", "secret123")
        self.client.force_authenticate(user=admin)

        owners = self.client.get("/api/platform/owners/")
        self.assertEqual(owners.status_code, 200, owners.content)
        self.assertTrue(any(row["school"] == self.school.id for row in owners.data))

        searched = self.client.get(
            "/api/platform/owners/", {"search": self.school.name}
        )
        self.assertEqual(searched.status_code, 200, searched.content)
        self.assertEqual(len(searched.data), 1)

        url = f"/api/platform/schools/{self.school.id}/owner/"
        bad = self.client.patch(url, {"owner": self.cashier.id}, format="json")
        self.assertEqual(bad.status_code, 400, bad.content)

        new_director = User.objects.create_user(
            "newdir", password="secret123", role=User.Role.DIRECTOR
        )
        assigned = self.client.patch(url, {"owner": new_director.id}, format="json")
        self.assertEqual(assigned.status_code, 200, assigned.content)

        self.school.refresh_from_db()
        self.assertEqual(self.school.owner_id, new_director.id)
        membership = UserSchoolMembership.objects.get(
            user=new_director, school=self.school
        )
        self.assertEqual(membership.role, User.Role.DIRECTOR)
