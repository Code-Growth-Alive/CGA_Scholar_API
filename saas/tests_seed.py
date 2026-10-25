from io import StringIO

from django.core.management import call_command
from django.test import TestCase, override_settings

from academic.models import Staff, Student
from attendance.models import AttendanceLine, AttendanceSession, FingerprintTemplate
from fees.models import FeeItem, FeeScale, StudentDebt
from payroll.models import Payslip
from saas.models import School, User
from treasury.models import CashBox, Transaction

SEED_PASSWORD = "password@2026"
FAST_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class SeedDemoTests(TestCase):
    def _seed(self, *args):
        call_command("seed_demo", *args, stdout=StringIO())

    def _counts(self):
        return {
            "schools": School.objects.count(),
            "staff": Staff.objects.count(),
            "students": Student.objects.count(),
            "sessions": AttendanceSession.objects.count(),
            "lines": AttendanceLine.objects.count(),
            "fingerprints": FingerprintTemplate.objects.count(),
            "fee_items": FeeItem.objects.count(),
            "fee_scales": FeeScale.objects.count(),
            "debts": StudentDebt.objects.count(),
            "cash_boxes": CashBox.objects.count(),
            "transactions": Transaction.objects.count(),
            "payslips": Payslip.objects.count(),
        }

    def test_seed_is_idempotent(self):
        self._seed()
        first = self._counts()
        self._seed()
        self.assertEqual(first, self._counts())

        self.assertEqual(first["schools"], 1)
        self.assertEqual(first["staff"], 9)
        self.assertEqual(first["students"], 5)
        self.assertEqual(first["sessions"], 20)
        self.assertEqual(first["fingerprints"], 3)
        self.assertEqual(first["fee_items"], 3)
        self.assertEqual(first["fee_scales"], 9)
        self.assertEqual(first["debts"], 15)
        self.assertEqual(first["cash_boxes"], 2)
        self.assertEqual(first["transactions"], 4)
        self.assertEqual(first["payslips"], 3)
        self.assertGreater(first["lines"], 0)

    def test_all_demo_accounts_use_expected_password(self):
        self._seed()
        usernames = (
            "admin", "promoteur", "directeur", "proviseur", "caissier",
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

    def test_reset_recreates_same_volume(self):
        self._seed()
        before = self._counts()
        self._seed("--reset")
        self.assertEqual(before, self._counts())
