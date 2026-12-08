"""Rôles, permissions, approbations et nouvelles fonctionnalités (décembre 2026)."""

from datetime import date, time, timedelta
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

from academic.models import (
    Class,
    Direction,
    Staff,
    Student,
    StudentClassHistory,
)
from attendance.models import AttendanceLine, AttendanceSession
from core.models import ApprovalRequest
from fees.models import FeeItem, FeeScale, StudentDebt
from saas.models import (
    Plan,
    RoleDefinition,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
    User,
    UserSchoolMembership,
)
from treasury.models import Allocation, CashBox, ExchangeRate, Transaction
from treasury.services import default_school_fee_rule

FAST_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]

# Une année scolaire en cours, quelle que soit la date d'exécution des tests.
TODAY = timezone.localdate()
YEAR_START = date(TODAY.year - (0 if TODAY.month >= 8 else 1), 8, 1)
YEAR_END = date(YEAR_START.year + 1, 7, 31)


def _png():
    import io

    from PIL import Image

    buffer = io.BytesIO()
    Image.new("RGB", (2, 2), "#0d5c8c").save(buffer, format="PNG")
    return buffer.getvalue()


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class RoleTestBase(TestCase):
    """Établissement avec deux directions et un compte par rôle."""

    def setUp(self):
        self.client = APIClient()
        self.school = School.objects.create(name="École RBAC")
        self.other_school = School.objects.create(name="École Voisine")
        default_school_fee_rule(self.school)
        SchoolSettings.objects.create(school=self.school)
        self.year = SchoolYear.objects.create(
            school=self.school, name=f"{YEAR_START.year}-{YEAR_END.year}",
            start_date=YEAR_START, end_date=YEAR_END, is_active=True,
        )
        self.primary = Direction.objects.create(
            school=self.school, code=Direction.Code.PRIMARY, name="Primaire"
        )
        self.secondary = Direction.objects.create(
            school=self.school, code=Direction.Code.SECONDARY, name="Secondaire"
        )
        self.class_p = Class.objects.create(name="5e Primaire", level="5e", direction=self.primary)
        self.class_s = Class.objects.create(name="3e Commerciale", level="3ème", direction=self.secondary)
        self.box_p = CashBox.objects.create(
            school=self.school, code="P", label="Caisse Primaire", direction=self.primary
        )
        self.box_s = CashBox.objects.create(
            school=self.school, code="S", label="Caisse Secondaire", direction=self.secondary
        )
        self.admin = User.objects.create_superuser("root", "root@x.test", "secret123")
        self.admin.role = User.Role.CGA_ADMIN
        self.admin.save()
        self.promoter = self._member("prom", User.Role.PROMOTER)
        self.school.owner = self.promoter
        self.school.save()
        self.proviseur = self._member("prov", User.Role.SUPERVISOR)
        self.directeur = self._member("dirp", User.Role.DIRECTOR, direction=self.primary)
        self.prefet = self._member("pref", User.Role.PREFECT)
        self.cashier = self._member("cash", User.Role.CASHIER, cash_box=self.box_p)
        self.accountant = self._member("compta", User.Role.ACCOUNTANT)

        self.student_p = Student.objects.create_user("elp", "elp@x.test", school=self.school)
        self.student_s = Student.objects.create_user("els", "els@x.test", school=self.school)
        for student, klass in ((self.student_p, self.class_p), (self.student_s, self.class_s)):
            StudentClassHistory.objects.create(
                student=student, school_class=klass, school_year=self.year,
                start_date=YEAR_START,
            )
        self.fee = FeeItem.objects.create(school=self.school, label="Scolarité")

    def _member(self, username, role, direction=None, cash_box=None):
        user = User.objects.create_user(
            username, f"{username}@x.test", "secret123", role=role
        )
        UserSchoolMembership.objects.create(
            user=user, school=self.school, role=role, direction=direction,
            cash_box=cash_box, is_primary=True,
        )
        return user

    def as_user(self, user):
        self.client = APIClient()
        self.client.force_authenticate(user=user)
        return self.client

    def payment(self, user, box=None, amount="50.00", tx_type="STUDENT_PAYMENT", **extra):
        payload = {
            "cash_box": (box or self.box_p).id,
            "type": tx_type,
            "amount": amount,
            "currency": "USD",
        }
        if tx_type == "STUDENT_PAYMENT":
            payload.update({"student": self.student_p.id, "fee_item": self.fee.id})
        payload.update(extra)
        return self.as_user(user).post("/api/transactions/", payload, format="json")


class DynamicRoleTests(RoleTestBase):
    def test_system_roles_are_seeded_and_catalog_is_exposed(self):
        codes = set(RoleDefinition.objects.values_list("code", flat=True))
        self.assertTrue(
            {"cga_admin", "promoter", "supervisor", "director", "prefect", "cashier", "accountant"}
            <= codes
        )
        catalog = self.as_user(self.proviseur).get("/api/permissions/")
        self.assertEqual(catalog.status_code, 200, catalog.content)
        codes = {p["code"] for group in catalog.data for p in group["permissions"]}
        self.assertIn("finance.outflow", codes)

    def test_only_admin_manages_roles_and_custom_role_grants_access(self):
        payload = {
            "code": "secretaire",
            "name": "Secrétaire",
            "permissions": ["students.view", "students.manage", "classes.view"],
        }
        denied = self.as_user(self.promoter).post("/api/roles/", payload, format="json")
        self.assertEqual(denied.status_code, 403, denied.content)
        created = self.as_user(self.admin).post("/api/roles/", payload, format="json")
        self.assertEqual(created.status_code, 201, created.content)
        bad = self.as_user(self.admin).post(
            "/api/roles/", {"code": "x", "name": "X", "permissions": ["nope.perm"]}, format="json"
        )
        self.assertEqual(bad.status_code, 400, bad.content)

        secretary = self._member("secr", "secretaire")
        listed = self.as_user(secretary).get("/api/students/")
        self.assertEqual(listed.status_code, 200, listed.content)
        # données de référence (hors finances) lisibles par tout membre ; le reste reste fermé
        self.assertEqual(self.as_user(secretary).get("/api/classes/").status_code, 200)
        self.assertEqual(self.as_user(secretary).get("/api/fee-items/").status_code, 403)
        debts = self.as_user(secretary).get("/api/debts/")
        self.assertEqual(debts.status_code, 403, debts.content)
        me = self.as_user(secretary).get("/api/me/")
        self.assertEqual(me.data["role_display"], "Secrétaire")
        self.assertIn("students.manage", me.data["permissions"])

        # Retirer une permission la retire immédiatement.
        self.as_user(self.admin).patch(
            "/api/roles/secretaire/", {"permissions": ["classes.view"]}, format="json"
        )
        self.assertEqual(self.as_user(secretary).get("/api/students/").status_code, 403)

        system_delete = self.as_user(self.admin).delete("/api/roles/promoter/")
        self.assertEqual(system_delete.status_code, 403, system_delete.content)


class UserAdministrationTests(RoleTestBase):
    def test_admin_creates_user_with_default_password_and_membership(self):
        denied = self.as_user(self.promoter).post(
            "/api/users/", {"username": "nouveau", "email": "n@x.test"}, format="json"
        )
        self.assertEqual(denied.status_code, 403, denied.content)

        with self.settings(DEFAULT_USER_PASSWORD="Bienvenue2026!"):
            created = self.as_user(self.admin).post(
                "/api/users/",
                {
                    "username": "nouveau",
                    "email": "n@x.test",
                    "role": "cashier",
                    "school": self.school.id,
                    "cash_box": self.box_s.id,
                },
                format="json",
            )
        self.assertEqual(created.status_code, 201, created.content)
        self.assertEqual(created.data["initial_password"], "Bienvenue2026!")
        self.assertTrue(created.data["must_change_password"])
        user = User.objects.get(username="nouveau")
        self.assertTrue(user.check_password("Bienvenue2026!"))
        membership = UserSchoolMembership.objects.get(user=user, school=self.school)
        self.assertEqual(membership.cash_box_id, self.box_s.id)

        login = APIClient().post(
            "/api/auth/login/", {"username": "nouveau", "password": "Bienvenue2026!"}, format="json"
        )
        self.assertEqual(login.status_code, 200, login.content)
        self.assertTrue(login.data["user"]["must_change_password"])

    def test_admin_edits_deactivates_and_resets_password(self):
        client = self.as_user(self.admin)
        edited = client.patch(f"/api/users/{self.cashier.id}/", {"first_name": "Rose"}, format="json")
        self.assertEqual(edited.status_code, 200, edited.content)
        off = client.post(f"/api/users/{self.cashier.id}/deactivate/")
        self.assertEqual(off.status_code, 200, off.content)
        self.cashier.refresh_from_db()
        self.assertFalse(self.cashier.is_active)
        on = client.post(f"/api/users/{self.cashier.id}/activate/")
        self.assertEqual(on.status_code, 200, on.content)
        reset = client.post(f"/api/users/{self.cashier.id}/reset-password/", {}, format="json")
        self.assertEqual(reset.status_code, 200, reset.content)
        self.cashier.refresh_from_db()
        self.assertTrue(self.cashier.check_password(reset.data["new_password"]))
        self.assertTrue(self.cashier.must_change_password)

        change = self.as_user(self.cashier).post(
            "/api/auth/change-password/",
            {
                "old_password": reset.data["new_password"],
                "new_password": "NouveauSecret2026",
                "new_password_confirm": "NouveauSecret2026",
            },
            format="json",
        )
        self.assertEqual(change.status_code, 200, change.content)
        self.cashier.refresh_from_db()
        self.assertFalse(self.cashier.must_change_password)

    def test_self_registration_then_admin_approval(self):
        register = APIClient().post(
            "/api/auth/register/",
            {
                "username": "candidat",
                "email": "candidat@x.test",
                "password": "MotDePasse2026",
                "password_confirm": "MotDePasse2026",
            },
            format="json",
        )
        self.assertEqual(register.status_code, 201, register.content)
        pending = self.as_user(self.admin).get("/api/users/pending/")
        self.assertEqual(pending.status_code, 200, pending.content)
        target = next(u for u in pending.data["results"] if u["username"] == "candidat")
        approved = self.as_user(self.admin).post(
            f"/api/users/{target['id']}/approve/",
            {"role": "accountant", "school": self.school.id},
            format="json",
        )
        self.assertEqual(approved.status_code, 200, approved.content)
        user = User.objects.get(username="candidat")
        self.assertTrue(user.is_active)
        self.assertEqual(user.role, "accountant")
        self.assertTrue(UserSchoolMembership.objects.filter(user=user, school=self.school).exists())

    def test_proviseur_reads_users_but_cannot_modify_them(self):
        client = self.as_user(self.proviseur)
        self.assertEqual(client.get("/api/users/").status_code, 200)
        self.assertEqual(
            client.patch(f"/api/users/{self.cashier.id}/", {"first_name": "X"}, format="json").status_code,
            403,
        )
        self.assertEqual(
            client.post("/api/users/", {"username": "z", "email": "z@x.test"}, format="json").status_code,
            403,
        )

    def test_memberships_managed_by_admin_not_by_promoter(self):
        url = f"/api/schools/{self.school.id}/memberships/"
        self.assertEqual(self.as_user(self.promoter).get(url).status_code, 200)
        newcomer = User.objects.create_user("newcomer", "nc@x.test", "secret123")
        denied = self.as_user(self.promoter).post(
            url, {"user": newcomer.id, "role": "prefect"}, format="json"
        )
        self.assertEqual(denied.status_code, 403, denied.content)
        created = self.as_user(self.admin).post(
            url, {"user": newcomer.id, "role": "prefect"}, format="json"
        )
        self.assertEqual(created.status_code, 201, created.content)


class SchoolAdministrationTests(RoleTestBase):
    def test_promoter_edits_school_information_and_logo(self):
        client = self.as_user(self.promoter)
        patched = client.patch(
            f"/api/schools/{self.school.id}/", {"name": "École RBAC Plus", "phone": "+243 1"},
            format="json",
        )
        self.assertEqual(patched.status_code, 200, patched.content)
        logo = client.post(
            f"/api/schools/{self.school.id}/logo/",
            {"logo": SimpleUploadedFile("logo.png", _png(), content_type="image/png")},
            format="multipart",
        )
        self.assertEqual(logo.status_code, 200, logo.content)
        self.school.refresh_from_db()
        self.assertTrue(self.school.logo.name.startswith("school_logos/"))
        self.school.logo.delete(save=False)

        multipart = client.patch(
            f"/api/schools/{self.school.id}/",
            {"legal_name": "SARL", "logo": SimpleUploadedFile("l.png", _png(), content_type="image/png")},
            format="multipart",
        )
        self.assertEqual(multipart.status_code, 200, multipart.content)
        self.school.refresh_from_db()
        self.school.logo.delete(save=False)

        denied = self.as_user(self.proviseur).patch(
            f"/api/schools/{self.school.id}/", {"name": "X"}, format="json"
        )
        self.assertEqual(denied.status_code, 403, denied.content)

    def test_general_settings_are_exclusive_to_promoter(self):
        settings_row = SchoolSettings.objects.get(school=self.school)
        url = f"/api/settings/{settings_row.id}/"
        for user in (self.proviseur, self.directeur, self.accountant, self.prefet):
            response = self.as_user(user).patch(url, {"document_footer": "X"}, format="json")
            self.assertEqual(response.status_code, 403, (user.username, response.content))
        ok = self.as_user(self.promoter).patch(
            url, {"revenue_split_personnel": "70.00"}, format="json"
        )
        self.assertEqual(ok.status_code, 200, ok.content)
        self.assertEqual(ok.data["revenue_split_operations"], "30.00")
        current = self.as_user(self.cashier).get("/api/settings/current/")
        self.assertEqual(current.status_code, 200, current.content)

        payment = self.payment(self.cashier, amount="100.00")
        self.assertEqual(payment.status_code, 201, payment.content)
        amounts = dict(
            Allocation.objects.filter(source_id=payment.data["id"]).values_list("bucket", "amount")
        )
        self.assertEqual(amounts, {"PERSONNEL": Decimal("70.00"), "OPERATIONS": Decimal("30.00")})

    def test_setup_without_director_lists_pending_directions(self):
        school = School.objects.create(name="Nouvelle école")
        response = self.as_user(self.admin).post(
            f"/api/schools/{school.id}/setup/", {"start_date": "2027-08-01"}, format="json"
        )
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(len(response.data["pending_directors"]), 3)
        year = SchoolYear.objects.get(school=school)
        self.assertEqual(year.name, "2027-2028")
        self.assertEqual(year.start_date, date(2027, 8, 1))

        again = self.as_user(self.admin).post(
            f"/api/schools/{school.id}/setup/",
            {"directors": {"PRIMARY": {"username": "dir-nouveau", "email": "dn@x.test"}}},
            format="json",
        )
        self.assertEqual(again.status_code, 200, again.content)
        self.assertEqual(len(again.data["pending_directors"]), 2)
        created = again.data["directors_created"][0]
        self.assertTrue(created["initial_password"])
        membership = UserSchoolMembership.objects.get(user_id=created["user"], school=school)
        self.assertEqual(membership.role, "director")
        self.assertEqual(membership.direction.code, "PRIMARY")

        denied = self.as_user(self.promoter).post(f"/api/schools/{self.school.id}/setup/", {})
        self.assertEqual(denied.status_code, 403)


class AcademicYearTests(RoleTestBase):
    def test_new_year_starting_in_august_is_accepted(self):
        client = self.as_user(self.promoter)
        start = YEAR_START.replace(year=YEAR_START.year + 1)
        created = client.post(
            "/api/school-years/",
            {"start_date": start.isoformat(), "end_date": start.replace(year=start.year + 1, month=6, day=30).isoformat()},
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.content)
        self.assertEqual(created.data["name"], f"{start.year}-{start.year + 1}")

        duplicate = client.post(
            "/api/school-years/",
            {
                "name": f"{start.year}–{start.year + 1}",
                "start_date": start.isoformat(),
                "end_date": start.replace(year=start.year + 1).isoformat(),
            },
            format="json",
        )
        self.assertEqual(duplicate.status_code, 400, duplicate.content)
        self.assertIn("existe déjà", str(duplicate.data["name"]))

        bad = client.post(
            "/api/school-years/",
            {"name": "X", "start_date": "2030-08-01", "end_date": "2030-07-01"},
            format="json",
        )
        self.assertEqual(bad.status_code, 400, bad.content)

    def test_switching_years_preserves_cash_and_students_and_filters_views(self):
        payment = self.payment(self.cashier, amount="80.00")
        self.assertEqual(payment.status_code, 201, payment.content)
        balance_before = self.box_p.balance("USD")

        client = self.as_user(self.promoter)
        next_start = YEAR_START.replace(year=YEAR_START.year + 1)
        new_year = client.post(
            "/api/school-years/",
            {"start_date": next_start.isoformat(), "end_date": next_start.replace(year=next_start.year + 1).isoformat()},
            format="json",
        ).data
        activated = client.post(f"/api/school-years/{new_year['id']}/activate/")
        self.assertEqual(activated.status_code, 200, activated.content)
        self.assertEqual(self.box_p.balance("USD"), balance_before)
        self.assertEqual(Student.objects.filter(school=self.school).count(), 2)

        current = client.get("/api/transactions/", {"school_year": new_year["id"]})
        self.assertEqual(current.data["count"], 0)
        previous = client.get("/api/transactions/", {"school_year": self.year.id})
        self.assertEqual(previous.data["count"], 1)
        students_old = client.get("/api/students/", {"school_year": self.year.id})
        self.assertEqual(students_old.data["count"], 2)
        students_new = client.get("/api/students/", {"school_year": new_year["id"]})
        self.assertEqual(students_new.data["count"], 0)
        everyone = client.get("/api/students/")
        self.assertEqual(everyone.data["count"], 2)

        switched = client.post("/api/me/active-school-year/", {"school_year": self.year.id}, format="json")
        self.assertEqual(switched.status_code, 200, switched.content)
        self.assertTrue(switched.data["user"]["active_school_year"]["selected"])
        remembered = client.get("/api/transactions/")
        self.assertEqual(remembered.data["count"], 1)
        header = client.get("/api/transactions/", HTTP_X_SCHOOL_YEAR_ID=str(new_year["id"]))
        self.assertEqual(header.data["count"], 0)
        summary = client.get(f"/api/school-years/{self.year.id}/summary/")
        self.assertEqual(summary.status_code, 200, summary.content)
        self.assertEqual(summary.data["students_enrolled"], 2)

        foreign = SchoolYear.objects.create(
            school=self.other_school, name="Autre", start_date=YEAR_START, end_date=YEAR_END
        )
        denied = client.get("/api/transactions/", {"school_year": foreign.id})
        self.assertEqual(denied.status_code, 403, denied.content)


class ScopeTests(RoleTestBase):
    def test_class_levels_are_numeric(self):
        self.class_p.refresh_from_db()
        self.class_s.refresh_from_db()
        self.assertEqual((self.class_p.level, self.class_s.level), ("5", "3"))
        created = self.as_user(self.promoter).post(
            "/api/classes/",
            {"direction": self.primary.id, "name": "6ème A", "level": "6ème"},
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.content)
        self.assertEqual(created.data["level"], "6")

    def test_director_is_read_only_within_direction(self):
        client = self.as_user(self.directeur)
        students = client.get("/api/students/")
        self.assertEqual(students.status_code, 200, students.content)
        self.assertEqual([row["id"] for row in students.data["results"]], [self.student_p.id])
        self.assertEqual(client.get(f"/api/students/{self.student_s.id}/").status_code, 404)
        classes = client.get("/api/classes/")
        self.assertEqual({row["id"] for row in classes.data["results"]}, {self.class_p.id})
        denied = client.post(
            "/api/students/", {"username": "x", "first_name": "X", "last_name": "Y"}, format="json"
        )
        self.assertEqual(denied.status_code, 403, denied.content)
        self.assertEqual(client.get("/api/transactions/").status_code, 403)

    def test_attendance_lock_by_proviseur_and_corrections_by_director(self):
        teacher_p = Staff.objects.create_user(
            "ensp", "ensp@x.test", school=self.school, employee_number="T1",
            staff_type="teacher", direction=self.primary,
        )
        Staff.objects.create_user(
            "enss", "enss@x.test", school=self.school, employee_number="T2",
            staff_type="teacher", direction=self.secondary,
        )
        sessions = {}
        for direction in (self.primary, self.secondary):
            created = self.as_user(self.proviseur).post(
                "/api/attendance/sessions/",
                {"direction": direction.id, "school_year": self.year.id, "date": TODAY.isoformat()},
                format="json",
            )
            self.assertEqual(created.status_code, 201, created.content)
            sessions[direction.code] = created.data["id"]

        denied_lock = self.as_user(self.directeur).post(
            f"/api/attendance/sessions/{sessions['PRIMARY']}/validate/"
        )
        self.assertEqual(denied_lock.status_code, 403, denied_lock.content)
        for session_id in sessions.values():
            locked = self.as_user(self.proviseur).post(f"/api/attendance/sessions/{session_id}/validate/")
            self.assertEqual(locked.status_code, 200, locked.content)

        line_p = AttendanceLine.objects.get(session_id=sessions["PRIMARY"], staff=teacher_p)
        line_s = AttendanceLine.objects.get(session_id=sessions["SECONDARY"])
        edit = self.as_user(self.proviseur).patch(
            f"/api/attendance/lines/{line_p.id}/", {"status": "PRESENT"}, format="json"
        )
        self.assertEqual(edit.status_code, 400, edit.content)
        correction = self.as_user(self.directeur).post(
            "/api/attendance/corrections/",
            {"line": line_p.id, "new_status": "LATE", "reason": "Arrivé à 8h10"},
            format="json",
        )
        self.assertEqual(correction.status_code, 201, correction.content)
        self.assertEqual(correction.data["old_status"], "ABSENT")
        line_p.refresh_from_db()
        self.assertEqual(line_p.status, "LATE")
        other = self.as_user(self.directeur).post(
            "/api/attendance/corrections/",
            {"line": line_s.id, "new_status": "PRESENT", "reason": "Hors direction"},
            format="json",
        )
        self.assertIn(other.status_code, (400, 403), other.content)

        report = self.as_user(self.proviseur).get("/api/attendance/reports/", {"group_by": "month"})
        self.assertEqual(report.status_code, 200, report.content)
        director_report = self.as_user(self.directeur).get("/api/attendance/reports/")
        staff_ids = {row["staff"] for period in director_report.data for row in period["staff"]}
        self.assertEqual(staff_ids, {teacher_p.id})

    def test_cashier_and_accountant_lookups_and_inflow_scope(self):
        ExchangeRate.objects.create(
            school=self.school, date=TODAY, source_currency="USD",
            target_currency="CDF", rate=Decimal("2800"),
        )
        for user in (self.cashier, self.accountant):
            client = self.as_user(user)
            for url in (
                "/api/students/", f"/api/students/{self.student_p.id}/", "/api/directions/",
                "/api/classes/", "/api/school-years/", "/api/exchange-rates/",
                "/api/exchange-rates/current/", "/api/fee-items/", "/api/debts/",
                "/api/cashier/students/",
            ):
                response = client.get(url)
                self.assertEqual(response.status_code, 200, (user.username, url, response.content))
            self.assertEqual(
                client.post("/api/students/", {"username": "z"}, format="json").status_code, 403
            )
            self.assertEqual(
                client.post(
                    "/api/exchange-rates/",
                    {"date": TODAY.isoformat(), "source_currency": "CDF",
                     "target_currency": "USD", "rate": "0.0003"},
                    format="json",
                ).status_code,
                403,
            )

        self.assertEqual(self.payment(self.cashier).status_code, 201)
        other_box = self.payment(self.cashier, box=self.box_s, student=self.student_s.id)
        self.assertEqual(other_box.status_code, 403, other_box.content)
        expense = self.payment(self.cashier, tx_type="EXPENSE", amount="10.00", reason="Craies")
        self.assertEqual(expense.status_code, 403, expense.content)
        self.assertEqual(self.payment(self.accountant, amount="20.00").status_code, 201)
        self.assertEqual(
            self.payment(self.accountant, tx_type="EXPENSE", amount="5.00").status_code, 403
        )

    def test_prefect_handles_outflows_with_threshold_approval(self):
        """Mode « seuil » : sous le seuil, la sortie va directement au percepteur."""
        SchoolSettings.objects.filter(school=self.school).update(
            outflow_approval_mode=SchoolSettings.OutflowApprovalMode.THRESHOLD
        )
        self.payment(self.cashier, amount="900.00")
        small = self.payment(self.prefet, tx_type="EXPENSE", amount="120.00", reason="Fournitures")
        self.assertEqual(small.status_code, 201, small.content)
        self.assertEqual(small.data["status"], "APPROVED")
        self.assertEqual(small.data["flow"], "out")
        inflow = self.payment(self.prefet, amount="10.00")
        self.assertEqual(inflow.status_code, 403, inflow.content)

        big = self.payment(self.prefet, tx_type="EXPENSE", amount="650.00", reason="Toiture")
        self.assertEqual(big.status_code, 201, big.content)
        self.assertEqual(big.data["status"], "PENDING_APPROVAL")
        listing = self.as_user(self.prefet).get("/api/transactions/")
        self.assertTrue(all(row["flow"] == "out" for row in listing.data["results"]))
        self.assertEqual(
            self.as_user(self.prefet).post(f"/api/transactions/{big.data['id']}/approve/").status_code,
            403,
        )
        approved = self.as_user(self.promoter).post(f"/api/transactions/{big.data['id']}/approve/")
        self.assertEqual(approved.status_code, 200, approved.content)
        self.assertEqual(approved.data["status"], "APPROVED")
        for tx in (small, big):
            paid = self.as_user(self.cashier).post(f"/api/transactions/{tx.data['id']}/disburse/")
            self.assertEqual(paid.status_code, 200, paid.content)
            self.assertEqual(paid.data["status"], "POSTED")

        ExchangeRate.objects.create(
            school=self.school, date=TODAY, source_currency="USD",
            target_currency="CDF", rate=Decimal("2800"),
        )
        cdf = self.payment(
            self.prefet, tx_type="EXPENSE", amount="1500000.00", currency="CDF", reason="Salle"
        )
        self.assertEqual(cdf.data["status"], "PENDING_APPROVAL", cdf.content)

        summary = self.as_user(self.promoter).get("/api/transactions/summary/")
        self.assertEqual(summary.status_code, 200, summary.content)
        self.assertEqual(summary.data["totals"]["USD"]["outflow"], "770.00")
        self.assertEqual(summary.data["pending_approval"], 1)


class ApprovalWorkflowTests(RoleTestBase):
    def test_reversal_by_accountant_requires_promoter_approval(self):
        payment = self.payment(self.accountant, amount="60.00")
        pending = self.as_user(self.accountant).post(
            f"/api/transactions/{payment.data['id']}/reverse/", {"reason": "Doublon"}, format="json"
        )
        self.assertEqual(pending.status_code, 202, pending.content)
        approval_id = pending.data["approval_request"]["id"]
        self.assertEqual(
            Transaction.objects.get(pk=payment.data["id"]).status, Transaction.Status.POSTED
        )
        mine = self.as_user(self.accountant).get("/api/approval-requests/")
        self.assertEqual(mine.data["count"], 1)
        self.assertEqual(
            self.as_user(self.accountant).post(f"/api/approval-requests/{approval_id}/approve/").status_code,
            403,
        )
        inbox = self.as_user(self.promoter).get("/api/approval-requests/", {"status": "PENDING"})
        self.assertEqual(inbox.data["count"], 1)
        decided = self.as_user(self.promoter).post(
            f"/api/approval-requests/{approval_id}/approve/", {"note": "OK"}, format="json"
        )
        self.assertEqual(decided.status_code, 200, decided.content)
        self.assertEqual(decided.data["status"], "APPROVED")
        self.assertEqual(
            Transaction.objects.get(pk=payment.data["id"]).status, Transaction.Status.REVERSED
        )

    def test_sensitive_delete_and_discount_go_through_approval(self):
        deleted = self.as_user(self.proviseur).delete(f"/api/students/{self.student_s.id}/")
        self.assertEqual(deleted.status_code, 202, deleted.content)
        self.assertTrue(Student.objects.filter(pk=self.student_s.id).exists())
        approval = ApprovalRequest.objects.get(entity="academic.Student")
        rejected = self.as_user(self.promoter).post(
            f"/api/approval-requests/{approval.id}/reject/", {"note": "Non"}, format="json"
        )
        self.assertEqual(rejected.data["status"], "REJECTED")
        self.assertTrue(Student.objects.filter(pk=self.student_s.id).exists())

        again = self.as_user(self.proviseur).delete(f"/api/students/{self.student_s.id}/")
        approval_id = again.data["approval_request"]["id"]
        self.as_user(self.promoter).post(f"/api/approval-requests/{approval_id}/approve/")
        self.assertFalse(Student.objects.filter(pk=self.student_s.id).exists())

        direct = self.as_user(self.admin).delete(f"/api/students/{self.student_p.id}/")
        self.assertEqual(direct.status_code, 204, direct.content)

        student = Student.objects.create_user("eld", "eld@x.test", school=self.school)
        debt = StudentDebt.objects.create(
            student=student, fee_item=self.fee, school_year=self.year,
            amount_due=Decimal("100"), currency="USD",
        )
        payload = {"discount_amount": "25", "discount_reason": "Fratrie"}
        self.assertEqual(
            self.as_user(self.cashier).post(f"/api/debts/{debt.id}/discount/", payload, format="json").status_code,
            403,
        )
        role = RoleDefinition.objects.get(code="accountant")
        role.permissions = sorted(set(role.permissions) | {"debts.manage"})
        role.save()
        requested = self.as_user(self.accountant).post(
            f"/api/debts/{debt.id}/discount/", payload, format="json"
        )
        self.assertEqual(requested.status_code, 202, requested.content)
        self.as_user(self.promoter).post(
            f"/api/approval-requests/{requested.data['approval_request']['id']}/approve/"
        )
        debt.refresh_from_db()
        self.assertEqual(debt.discount_amount, Decimal("25"))
        self.assertEqual(debt.discount_approved_by, self.promoter)

    def test_update_through_approval_and_setting_disables_it(self):
        scale = FeeScale.objects.create(
            fee_item=self.fee, school_class=self.class_p, school_year=self.year,
            amount=Decimal("100"), currency="USD",
        )
        role = RoleDefinition.objects.get(code="accountant")
        role.permissions = sorted(set(role.permissions) | {"fees.manage"})
        role.save()
        pending = self.as_user(self.accountant).patch(
            f"/api/fee-scales/{scale.id}/", {"amount": "120.00"}, format="json"
        )
        self.assertEqual(pending.status_code, 202, pending.content)
        scale.refresh_from_db()
        self.assertEqual(scale.amount, Decimal("100"))
        self.as_user(self.promoter).post(
            f"/api/approval-requests/{pending.data['approval_request']['id']}/approve/"
        )
        scale.refresh_from_db()
        self.assertEqual(scale.amount, Decimal("120"))

        SchoolSettings.objects.filter(school=self.school).update(
            sensitive_actions_require_approval=False
        )
        direct = self.as_user(self.accountant).patch(
            f"/api/fee-scales/{scale.id}/", {"amount": "130.00"}, format="json"
        )
        self.assertEqual(direct.status_code, 200, direct.content)


class FeeConfigurationTests(RoleTestBase):
    def test_fee_restricted_to_class_and_debts_appear_immediately(self):
        client = self.as_user(self.promoter)
        created = client.post(
            "/api/fee-items/",
            {"label": "Location de salle", "direction": self.secondary.id, "classes": [self.class_s.id]},
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.content)
        self.assertEqual(created.data["scope"], "classes")
        fee_id = created.data["id"]

        wrong = client.post(
            "/api/fee-scales/",
            {"fee_item": fee_id, "school_class": self.class_p.id, "school_year": self.year.id,
             "amount": "20.00", "currency": "USD"},
            format="json",
        )
        self.assertEqual(wrong.status_code, 400, wrong.content)
        mismatch = client.post(
            "/api/fee-items/",
            {"label": "Erreur", "direction": self.primary.id, "classes": [self.class_s.id]},
            format="json",
        )
        self.assertEqual(mismatch.status_code, 400, mismatch.content)

        for_class = client.get("/api/fee-items/", {"school_class": self.class_p.id})
        self.assertNotIn(fee_id, [row["id"] for row in for_class.data["results"]])
        self.assertIn(self.fee.id, [row["id"] for row in for_class.data["results"]])

        configured = client.post(
            f"/api/fee-items/{fee_id}/configure-scales/",
            {"school_year": self.year.id, "amount": "20.00", "currency": "USD"},
            format="json",
        )
        self.assertEqual(configured.status_code, 200, configured.content)
        self.assertEqual(len(configured.data), 1)
        debt = StudentDebt.objects.get(student=self.student_s, fee_item_id=fee_id)
        self.assertEqual(debt.remaining, Decimal("20.00"))

        outstanding = client.get("/api/debts/", {"outstanding": "true"})
        self.assertEqual(outstanding.status_code, 200, outstanding.content)
        rows = {row["id"]: row for row in outstanding.data["results"]}
        self.assertIn(debt.id, rows)
        self.assertEqual(rows[debt.id]["remaining"], "20.00")

        late = Student.objects.create_user("late", "late@x.test", school=self.school)
        enrolled = client.post(
            "/api/student-class-histories/",
            {"student": late.id, "school_class": self.class_s.id, "school_year": self.year.id,
             "start_date": TODAY.isoformat()},
            format="json",
        )
        self.assertEqual(enrolled.status_code, 403, enrolled.content)
        enrolled = self.as_user(self.proviseur).post(
            "/api/student-class-histories/",
            {"student": late.id, "school_class": self.class_s.id, "school_year": self.year.id,
             "start_date": TODAY.isoformat()},
            format="json",
        )
        self.assertEqual(enrolled.status_code, 201, enrolled.content)
        self.assertTrue(StudentDebt.objects.filter(student=late, fee_item_id=fee_id).exists())


class AcademicModuleTests(RoleTestBase):
    def test_student_record_with_class_history(self):
        previous_year = SchoolYear.objects.create(
            school=self.school, name="Ancienne", start_date=YEAR_START - timedelta(days=365),
            end_date=YEAR_START - timedelta(days=30),
        )
        StudentClassHistory.objects.create(
            student=self.student_p, school_class=self.class_s, school_year=previous_year,
            start_date=previous_year.start_date, end_date=previous_year.end_date,
        )
        record = self.as_user(self.directeur).get(f"/api/students/{self.student_p.id}/record/")
        self.assertEqual(record.status_code, 200, record.content)
        self.assertEqual(len(record.data["class_history"]), 2)
        self.assertEqual(record.data["current_class"]["school_class"], self.class_p.id)
        self.assertNotIn("grades", record.data)
        self.assertIsNone(record.data["finance"])
        with_finance = self.as_user(self.promoter).get(f"/api/students/{self.student_p.id}/record/")
        self.assertIsNotNone(with_finance.data["finance"])

    def test_courses_grades_and_schedules_postponed(self):
        """Cours, notes et horaires sont reportés à la prochaine version."""
        client = self.as_user(self.admin)
        for path in ("/api/courses/", "/api/grades/", "/api/schedules/"):
            self.assertEqual(client.get(path).status_code, 404, path)
        perms = self.as_user(self.proviseur).get("/api/me/").data["permissions"]
        self.assertFalse([p for p in perms if p.split(".")[0] in ("courses", "grades", "schedules")])


class SubscriptionPlanTests(RoleTestBase):
    def test_plan_pricing_and_subscription_management(self):
        plan = self.as_user(self.admin).post(
            "/api/plans/",
            {"code": "BASIC", "name": "Basique", "price": "250.00", "currency": "USD",
             "billing_cycle": "yearly", "max_students": 200},
            format="json",
        )
        self.assertEqual(plan.status_code, 201, plan.content)
        self.assertEqual(
            self.as_user(self.promoter).post("/api/plans/", {"code": "X", "name": "X"}, format="json").status_code,
            403,
        )
        public = APIClient().get("/api/public/plans/")
        row = next(p for p in public.data["results"] if p["code"] == "BASIC")
        self.assertEqual(row["price"], "250.00")

        sub = self.as_user(self.admin).post(
            "/api/subscriptions/",
            {"school": self.school.id, "plan": plan.data["id"],
             "start_date": "2026-09-01", "end_date": "2027-08-31"},
            format="json",
        )
        self.assertEqual(sub.status_code, 201, sub.content)
        self.assertEqual(sub.data["price"], "250.00")
        self.assertEqual(
            self.as_user(self.promoter).get("/api/subscriptions/").data["count"], 1
        )
        self.assertEqual(
            self.as_user(self.promoter).patch(
                f"/api/subscriptions/{sub.data['id']}/", {"price": "1"}, format="json"
            ).status_code,
            403,
        )
        renewed = self.as_user(self.admin).post(f"/api/subscriptions/{sub.data['id']}/renew/")
        self.assertEqual(renewed.status_code, 200, renewed.content)
        self.assertEqual(renewed.data["end_date"], "2028-08-31")
        self.assertEqual(Subscription.objects.get(pk=sub.data["id"]).status, "active")
        self.assertTrue(Plan.objects.filter(code="BASIC", price=Decimal("250")).exists())


class HomePageTests(TestCase):
    def test_home_page_and_app_info(self):
        page = self.client.get("/")
        self.assertContains(page, "/static/branding/bshule-symbol-color.svg")
        self.assertContains(page, "/static/branding/bshule-favicon.svg")
        info = APIClient().get("/api/public/app-info/")
        self.assertTrue(info.data["logo_url"].endswith("/static/branding/bshule-logo-color.svg"))
        with self.settings(
            APP_LOGO_URL="/media/branding/logo.png",
            APP_SYMBOL_URL="/media/branding/symbol.png",
            APP_VERSION="9.9.9",
        ):
            page = self.client.get("/")
            self.assertEqual(page.status_code, 200)
            self.assertContains(page, "B-Shule")
            self.assertContains(page, "9.9.9")
            self.assertContains(page, "/media/branding/symbol.png")
            info = APIClient().get("/api/public/app-info/")
        self.assertEqual(info.status_code, 200, info.content)
        self.assertEqual(info.data["name"], "B-Shule")
        self.assertTrue(info.data["logo_url"].endswith("/media/branding/logo.png"))
        self.assertEqual(info.data["language"], "fr")
