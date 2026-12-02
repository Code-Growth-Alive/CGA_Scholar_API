from io import StringIO
from decimal import Decimal
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from django.core.management import call_command
from django.core.management.base import CommandError
from django.db.models import Sum
from django.test import SimpleTestCase, TestCase, override_settings
from rest_framework.test import APIClient

from academic.models import (
    Assignment, Class, Direction, Staff, Student,
)
from attendance.models import AttendanceLine, AttendanceSession
from fees.models import FeeItem, FeeScale, Installment, StudentDebt
from payroll.models import Payslip, SalaryContract
from saas.models import (
    RoleDefinition, School, SchoolYear, Subscription, User, UserSchoolMembership,
)
from treasury.models import (
    Allocation,
    AllocationRule,
    AllocationRuleLine,
    CashBox,
    CashClosure,
    ExchangeRate,
    ExpenseCategory,
    Transaction,
)
from treasury.services import revenue_allocation_report

SEED_PASSWORD = "123456789"
FAST_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


class SeedDemoEntrypointTests(SimpleTestCase):
    def test_direct_execution_from_commands_directory(self):
        commands_dir = Path(__file__).resolve().parent / "management" / "commands"
        environment = os.environ.copy()
        environment.pop("PYTHONPATH", None)
        result = subprocess.run(
            [sys.executable, "seed_demo.py", "--reset", "--help"],
            cwd=commands_dir,
            env=environment,
            capture_output=True,
            text=True,
            timeout=30,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("seed_demo", result.stdout)
        self.assertIn("--reset", result.stdout)

    def test_direct_execution_seeds_isolated_database(self):
        project_root = Path(__file__).resolve().parent.parent
        commands_dir = project_root / "saas" / "management" / "commands"
        with TemporaryDirectory() as directory:
            environment = os.environ.copy()
            environment.pop("PYTHONPATH", None)
            environment.update({
                "DJANGO_SETTINGS_MODULE": "main.settings",
                "DJANGO_SECRET_KEY": "test-only-secret-key",
                "DB_ENGINE": "django.db.backends.sqlite3",
                "DB_NAME": str(Path(directory) / "test.sqlite3"),
            })
            migrate = subprocess.run(
                [sys.executable, str(project_root / "manage.py"), "migrate", "--noinput"],
                cwd=project_root, env=environment, capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(migrate.returncode, 0, migrate.stderr)
            result = subprocess.run(
                [sys.executable, "seed_demo.py"],
                cwd=commands_dir, env=environment, capture_output=True, text=True, timeout=120,
            )
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertIn("Données de démonstration prêtes.", result.stdout)
            self.assertIn("Élèves: 5", result.stdout)


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class SeedDemoTests(TestCase):
    def _seed(self, *args):
        call_command("seed_demo", *args, stdout=StringIO())

    def _counts(self):
        return {
            "schools": School.objects.count(),
            "school_years": SchoolYear.objects.count(),
            "directions": Direction.objects.count(),
            "classes": Class.objects.count(),
            "staff": Staff.objects.count(),
            "memberships": UserSchoolMembership.objects.count(),
            "students": Student.objects.count(),
            "assignments": Assignment.objects.count(),
            "sessions": AttendanceSession.objects.count(),
            "lines": AttendanceLine.objects.count(),
            "fee_items": FeeItem.objects.count(),
            "fee_scales": FeeScale.objects.count(),
            "installments": Installment.objects.count(),
            "debts": StudentDebt.objects.count(),
            "subscriptions": Subscription.objects.count(),
            "cash_boxes": CashBox.objects.count(),
            "cash_closures": CashClosure.objects.count(),
            "exchange_rates": ExchangeRate.objects.count(),
            "expense_categories": ExpenseCategory.objects.count(),
            "transactions": Transaction.objects.count(),
            "allocation_rules": AllocationRule.objects.count(),
            "allocation_rule_lines": AllocationRuleLine.objects.count(),
            "allocations": Allocation.objects.count(),
            "salary_contracts": SalaryContract.objects.count(),
            "payslips": Payslip.objects.count(),
        }

    def test_seed_is_idempotent(self):
        self._seed()
        first = self._counts()
        self._seed()
        self.assertEqual(first, self._counts())

        self.assertEqual(first["schools"], 1)
        self.assertEqual(first["school_years"], 1)
        self.assertEqual(first["directions"], 2)
        self.assertEqual(first["classes"], 3)
        self.assertEqual(first["staff"], 10)
        self.assertEqual(first["memberships"], 10)
        self.assertEqual(first["students"], 5)
        self.assertEqual(first["assignments"], 5)
        self.assertEqual(first["sessions"], 20)
        self.assertEqual(first["fee_items"], 4)
        self.assertEqual(first["fee_scales"], 10)
        self.assertEqual(first["installments"], 27)
        self.assertEqual(first["debts"], 16)
        self.assertEqual(first["subscriptions"], 1)
        self.assertEqual(first["cash_boxes"], 2)
        self.assertEqual(first["cash_closures"], 2)
        self.assertEqual(first["exchange_rates"], 1)
        self.assertEqual(first["expense_categories"], 1)
        self.assertEqual(first["transactions"], 4)
        self.assertEqual(first["allocation_rules"], 1)
        self.assertEqual(first["allocation_rule_lines"], 2)
        self.assertEqual(first["allocations"], 4)
        self.assertEqual(first["salary_contracts"], 3)
        self.assertEqual(first["payslips"], 3)
        self.assertGreater(first["lines"], 0)
        school = School.objects.get(name="École Démo CGA")
        self.assertEqual(school.owner.username, "promoteur")
        directeur = UserSchoolMembership.objects.get(user__username="directeur")
        self.assertEqual(directeur.direction.code, "PRIMARY")
        rental = FeeItem.objects.get(label="Location de salle")
        self.assertEqual([c.name for c in rental.classes.all()], ["3e Commerciale"])
        self.assertEqual(
            set(RoleDefinition.objects.filter(is_system=True).values_list("code", flat=True)),
            {"cga_admin", "promoter", "supervisor", "director", "prefect", "cashier", "accountant"},
        )

    def test_seeded_financial_data_reconciles_and_excludes_other_income(self):
        self._seed()
        school = School.objects.get(name="École Démo CGA")
        rule = AllocationRule.objects.get(school=school)
        self.assertEqual(rule.lines.get(bucket=AllocationRuleLine.Bucket.PERSONNEL).percent,
                         Decimal("60.00"))
        self.assertEqual(rule.lines.get(bucket=AllocationRuleLine.Bucket.OPERATIONS).percent,
                         Decimal("40.00"))

        allocations = Allocation.objects.filter(school=school, is_reversal=False)
        self.assertEqual(
            allocations.filter(
                bucket=AllocationRuleLine.Bucket.PERSONNEL
            ).aggregate(total=Sum("amount"))["total"],
            Decimal("150.00"),
        )
        self.assertEqual(
            allocations.filter(
                bucket=AllocationRuleLine.Bucket.OPERATIONS
            ).aggregate(total=Sum("amount"))["total"],
            Decimal("100.00"),
        )
        self.assertFalse(
            Allocation.objects.filter(source__type=Transaction.Type.OTHER_INCOME).exists()
        )

        report = revenue_allocation_report([school.pk], "USD")
        school_fees = next(
            row for row in report["rows"] if row["code"] == AllocationRule.Code.SCHOOL_FEES
        )
        self.assertEqual(school_fees["total_collected"], Decimal("250.00"))
        self.assertEqual(
            school_fees["allocated"][AllocationRuleLine.Bucket.PERSONNEL],
            Decimal("150.00"),
        )
        self.assertEqual(
            school_fees["allocated"][AllocationRuleLine.Bucket.OPERATIONS],
            Decimal("100.00"),
        )
        self.assertTrue(report["reconciliation"]["ledger_matches_accounts"])

    def test_seeded_cashier_can_authenticate_and_search_students(self):
        self._seed()
        school = School.objects.get(name="École Démo CGA")
        membership = UserSchoolMembership.objects.get(
            user__username="caissier", school=school
        )
        self.assertEqual(membership.cash_box.code, "P")
        self.assertEqual(membership.direction.code, "PRIMARY")

        client = APIClient()
        login = client.post(
            "/api/auth/login/",
            {"username": "caissier", "password": SEED_PASSWORD},
            format="json",
        )
        self.assertEqual(login.status_code, 200, login.content)
        client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        students = client.get(
            "/api/cashier/students/",
            {"search": "Emma"},
            HTTP_X_SCHOOL_ID=school.pk,
        )
        self.assertEqual(students.status_code, 200, students.content)
        self.assertEqual(students.data["count"], 1)
        self.assertEqual(students.data["results"][0]["username"], "eleve1")

    def test_all_demo_accounts_use_expected_password(self):
        self._seed()
        usernames = (
            "admin", "promoteur", "directeur", "proviseur", "prefet", "caissier",
            "caissier2", "comptable", "enseignant1", "enseignant2",
            "enseignant3", "eleve1", "eleve2", "eleve3", "eleve4", "eleve5",
        )
        for username in usernames:
            user = User.objects.get(username=username)
            self.assertTrue(
                user.check_password(SEED_PASSWORD),
                f"{username} n'a pas le mot de passe attendu",
            )
            self.assertTrue(user.is_active)

    def test_seed_updates_existing_demo_passwords_only(self):
        self._seed()
        unrelated = User.objects.create_user(username="autre", password="unchanged-password")
        for username in ("admin", "caissier", "eleve1"):
            user = User.objects.get(username=username)
            user.set_password("ancien-mot-de-passe")
            user.save()

        self._seed()

        for username in ("admin", "caissier", "eleve1"):
            self.assertTrue(User.objects.get(username=username).check_password(SEED_PASSWORD))
        unrelated.refresh_from_db()
        self.assertTrue(unrelated.check_password("unchanged-password"))

    def test_reset_recreates_same_volume(self):
        self._seed()
        before = self._counts()
        self._seed("--reset")
        self.assertEqual(before, self._counts())

    def test_reset_does_not_delete_an_unrelated_account_on_name_collision(self):
        unrelated = User.objects.create_user(
            username="promoteur",
            email="promoteur@example.test",
            password="unchanged-password",
        )

        with self.assertRaisesMessage(CommandError, "existe hors du périmètre sûr"):
            self._seed("--reset")

        unrelated.refresh_from_db()
        self.assertTrue(unrelated.check_password("unchanged-password"))
        self.assertEqual(unrelated.email, "promoteur@example.test")
        self.assertFalse(School.objects.filter(name="École Démo CGA").exists())
