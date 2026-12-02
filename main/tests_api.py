"""Tests de fumée de bout en bout pour la couche de routes /api/v1."""
import json
import logging
from datetime import date

from django.test import SimpleTestCase, TestCase
from django.urls import reverse
from drf_spectacular.generators import SchemaGenerator
from rest_framework.test import APIClient

from academic.models import Class, Direction, Staff, Student, StudentClassHistory
from core.logging import JsonFormatter
from fees.models import FeeItem, FeeScale, StudentDebt
from core.rbac import ALL_PERMISSIONS
from saas.models import RoleDefinition, School, SchoolYear, User, UserSchoolMembership

FULL_ACCESS_ROLE = "gestionnaire_test"


def full_access_role():
    """Rôle personnalisé disposant de toutes les permissions (tests de bout en bout)."""
    RoleDefinition.objects.update_or_create(
        code=FULL_ACCESS_ROLE,
        defaults={"name": "Gestionnaire (tests)", "permissions": sorted(ALL_PERMISSIONS)},
    )
    return FULL_ACCESS_ROLE
from treasury.models import CashBox, Transaction


class OpenApiFrenchSchemaTests(SimpleTestCase):
    def test_every_operation_has_french_summary_description_and_tag(self):
        schema = SchemaGenerator().get_schema(request=None, public=True)
        operations = [
            operation
            for path_item in schema["paths"].values()
            for method, operation in path_item.items()
            if method in {"get", "post", "put", "patch", "delete"}
        ]

        self.assertGreater(len(operations), 0)
        for operation in operations:
            self.assertTrue(operation.get("summary"))
            self.assertTrue(operation.get("description"))
            self.assertTrue(operation.get("tags"))
            self.assertNotIn("auth", operation["tags"])

        self.assertIn(
            "Les paramètres",
            schema["paths"]["/api/transactions/"]["get"]["description"],
        )
        self.assertEqual(
            schema["paths"]["/api/auth/login/"]["post"]["summary"],
            "Se connecter",
        )
        self.assertIn("Synchronisation", schema["paths"]["/api/sync/upload/"]["post"]["tags"])


class ApiSmokeTests(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = User.objects.create_user("dir", password="secret123",
                                             role=full_access_role())
        self.school = School.objects.create(name="L'Amitié")
        UserSchoolMembership.objects.create(
            user=self.user, school=self.school, is_primary=True
        )
        self.year = SchoolYear.objects.create(
            school=self.school, name="2026-2027",
            start_date=date(2026, 9, 1), end_date=date(2027, 6, 30),
        )
        self.direction = Direction.objects.create(
            school=self.school, code=Direction.Code.PRIMARY, name="Primary"
        )
        self.klass = Class.objects.create(name="5e", direction=self.direction)
        self.student = Student.objects.create_user(
            "kaleb", password="x", school=self.school
        )
        StudentClassHistory.objects.create(
            student=self.student, school_class=self.klass,
            school_year=self.year, start_date=date(2026, 9, 1),
        )
        self.item = FeeItem.objects.create(
            school=self.school, created_by=self.user, label="Tuition"
        )
        FeeScale.objects.create(
            fee_item=self.item, school_class=self.klass, school_year=self.year,
            amount=100, currency="USD",
        )

    def login(self):
        resp = self.client.post(
            "/api/auth/login/",
            {"username": "dir", "password": "secret123"},
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
        return resp.data

    def test_login_and_me(self):
        data = self.login()
        self.assertIn("access", data)
        resp = self.client.get("/api/me/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(resp.data["username"], "dir")
        self.assertEqual(resp.data["role"], FULL_ACCESS_ROLE)
        self.assertIn("students.manage", resp.data["permissions"])

    def test_me_requires_auth(self):
        resp = self.client.get("/api/me/")
        self.assertEqual(resp.status_code, 401)

    def test_request_id_header(self):
        resp = self.client.get("/api/me/", HTTP_X_REQUEST_ID="correlation-123")
        self.assertEqual(resp.status_code, 401)
        self.assertEqual(resp["X-Request-ID"], "correlation-123")

    def test_json_log_formatter(self):
        record = logging.LogRecord(
            "core.request", logging.INFO, __file__, 1, "request completed", (), None
        )
        record.request_id = "abc123"
        payload = json.loads(JsonFormatter().format(record))
        self.assertEqual(payload["request_id"], "abc123")
        self.assertEqual(payload["message"], "request completed")

    def test_student_crud_roundtrip(self):
        self.login()
        resp = self.client.post(
            "/api/students/",
            {"username": "jojo", "school": self.school.id, "first_name": "Jojo"},
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        student_id = resp.data["id"]
        self.assertTrue(resp.data["matricule"].startswith("ELV-"))
        resp = self.client.get(f"/api/students/{student_id}/")
        self.assertEqual(resp.status_code, 200)
        resp = self.client.get("/api/students/", {"school": self.school.id})
        self.assertEqual(resp.data["count"], 2)

    def test_generate_debts_action_idempotent(self):
        self.login()
        url = f"/api/school-years/{self.year.id}/generate-debts/"
        resp = self.client.post(url)
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["created"], 1)
        resp = self.client.post(url)
        self.assertEqual(resp.data["created"], 0)
        self.assertEqual(StudentDebt.objects.count(), 1)

    def test_debt_discount_action(self):
        self.login()
        debt = StudentDebt.objects.create(
            student=self.student, fee_item=self.item, school_year=self.year,
            amount_due=100, currency="USD", created_by=self.user,
        )
        resp = self.client.post(
            f"/api/debts/{debt.id}/discount/",
            {"discount_amount": "10.00", "discount_reason": "Sibling"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["discount_amount"], "10.00")
        resp = self.client.post(
            f"/api/debts/{debt.id}/discount/", {"discount_amount": "5"}, format="json"
        )
        self.assertEqual(resp.status_code, 400)  # motif requis

    def test_transaction_numbering_and_journal(self):
        self.login()
        box = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="P", label="Primary", direction=self.direction,
        )
        resp = self.client.post(
            "/api/transactions/",
            {
                "school": self.school.id, "cash_box": box.id,
                "type": "OTHER_INCOME", "amount": "50.00", "currency": "USD",
                "reason": "Donation",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertRegex(resp.data["number"], r"^BIN-P-\d{4}-\d{6}$")
        resp = self.client.get(f"/api/cash-boxes/{box.id}/journal/")
        self.assertEqual(resp.status_code, 200)
        self.assertEqual(len(resp.data), 1)
        resp = self.client.get(f"/api/cash-boxes/{box.id}/")
        self.assertEqual(resp.data["balance_usd"], "50.00")
        self.assertIn(b'"balance_usd":"50.00"', resp.content)  # chaîne dans le JSON, jamais un flottant

    def test_idempotency_key_returns_original(self):
        self.login()
        box = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="P", label="Primary", direction=self.direction,
        )
        payload = {
            "school": self.school.id, "cash_box": box.id,
            "type": "OTHER_INCOME", "amount": "25.00", "currency": "USD",
            "idempotency_key": "abc-123",
        }
        r1 = self.client.post("/api/transactions/", payload, format="json")
        r2 = self.client.post("/api/transactions/", payload, format="json")
        self.assertEqual(r1.status_code, 201)
        self.assertEqual(r1.data["id"], r2.data["id"])
        self.assertEqual(Transaction.objects.count(), 1)

    def test_payslip_approve_and_pay_flow(self):
        self.login()
        staff = Staff.objects.create_user(
            "t1", password="x", school=self.school,
            employee_number="E1", staff_type=Staff.StaffType.TEACHER,
        )
        box = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="P", label="Primary", direction=self.direction,
        )
        resp = self.client.post(
            "/api/payslips/",
            {
                "school": self.school.id, "staff": staff.id, "period": "2026-10",
                "gross": "500.00", "currency": "USD",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        payslip_id = resp.data["id"]
        self.assertEqual(resp.data["net"], "500.00")
        resp = self.client.post(f"/api/payslips/{payslip_id}/approve/")
        self.assertEqual(resp.status_code, 200)
        # caisse vide : le percepteur ne peut pas payer en espèces
        resp = self.client.post(
            f"/api/payslips/{payslip_id}/pay/", {"cash_box": box.id}, format="json"
        )
        self.assertEqual(resp.status_code, 400, resp.content)
        funded = self.client.post(
            "/api/transactions/",
            {"school": self.school.id, "cash_box": box.id, "type": "OTHER_INCOME",
             "amount": "600.00", "currency": "USD", "reason": "Dotation"},
            format="json",
        )
        self.assertEqual(funded.status_code, 201, funded.content)
        resp = self.client.post(
            f"/api/payslips/{payslip_id}/pay/", {"cash_box": box.id}, format="json"
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["status"], "PAID")
        self.assertRegex(resp.data["number"], r"^PAY-P-\d{4}-\d{6}$")

    def test_attendance_session_flow(self):
        self.login()
        teacher = Staff.objects.create_user(
            "ens", password="x", school=self.school,
            employee_number="E9", staff_type=Staff.StaffType.TEACHER,
            direction=self.direction,
        )
        resp = self.client.post(
            "/api/attendance/sessions/",
            {
                "school": self.school.id, "direction": self.direction.id,
                "school_year": self.year.id,
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        session_id = resp.data["id"]
        self.assertEqual(len(resp.data["lines"]), 1)  # enseignant inscrit automatiquement
        resp = self.client.post(
            f"/api/attendance/sessions/{session_id}/mark-all-present/"
        )
        self.assertEqual(resp.data["updated"], 1)
        resp = self.client.post(
            f"/api/attendance/sessions/{session_id}/validate/"
        )
        self.assertEqual(resp.data["status"], "VALIDATED")
        resp = self.client.post(
            f"/api/attendance/sessions/{session_id}/unlock/"
        )
        self.assertEqual(resp.data["status"], "OPEN")

    def test_attendance_report(self):
        self.login()
        teacher = Staff.objects.create_user(
            "ens2", password="x", school=self.school,
            employee_number="E10", staff_type=Staff.StaffType.TEACHER,
            direction=self.direction,
        )
        resp = self.client.post(
            "/api/attendance/sessions/",
            {
                "school": self.school.id, "direction": self.direction.id,
                "school_year": self.year.id,
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        line_id = resp.data["lines"][0]["id"]
        self.client.patch(
            f"/api/attendance/lines/{line_id}/",
            {"status": "LATE", "arrival_time": "08:15"},
            format="json",
        )
        resp = self.client.get("/api/attendance/reports/?group_by=month")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(len(resp.data), 1)
        row = resp.data[0]["staff"][0]
        self.assertEqual(row["staff"], teacher.id)
        self.assertEqual((row["present"], row["late"], row["total"]), (0, 1, 1))
        self.assertAlmostEqual(row["rate"], 1.0)

        resp = self.client.get("/api/attendance/reports/?group_by=year")
        self.assertEqual(resp.status_code, 400)
