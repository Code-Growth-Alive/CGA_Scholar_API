from datetime import date, timedelta

from django.test import TestCase
from django.utils import timezone

from .models import School, SchoolSettings, SchoolYear, User


def make_school(name="Test School"):
    return School.objects.create(name=name)


class SchoolYearTests(TestCase):
    def setUp(self):
        self.school = make_school()
        self.owner = User.objects.create_user("owner", password="x", role=User.Role.DIRECTOR)

    def _year(self, name, start, end, active=False):
        return SchoolYear.objects.create(
            school=self.school,
            created_by=self.owner,
            name=name,
            start_date=start,
            end_date=end,
            is_active=active,
        )

    def test_only_one_active_year_per_school(self):
        y1 = self._year("2025-2026", date(2025, 9, 1), date(2026, 6, 30), active=True)
        y2 = self._year("2026-2027", date(2026, 9, 1), date(2027, 6, 30), active=True)
        y1.refresh_from_db()
        self.assertFalse(y1.is_active)
        self.assertTrue(y2.is_active)

    def test_each_school_keeps_its_own_active_year(self):
        other = make_school("Other")
        y1 = self._year("2025-2026", date(2025, 9, 1), date(2026, 6, 30), active=True)
        y2 = SchoolYear.objects.create(
            school=other, name="2025-2026",
            start_date=date(2025, 9, 1), end_date=date(2026, 6, 30), is_active=True,
        )
        self.assertTrue(y1.is_active)
        self.assertTrue(y2.is_active)

    def test_duplicate_name_in_same_school_rejected(self):
        self._year("2025-2026", date(2025, 9, 1), date(2026, 6, 30))
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            self._year("2025-2026", date(2025, 9, 2), date(2026, 6, 30))

    def test_invalid_date_range_clean(self):
        from django.core.exceptions import ValidationError

        y = self._year("bad", date(2026, 6, 30), date(2025, 9, 1))
        with self.assertRaisesMessage(
            ValidationError,
            "La date de fin doit être postérieure à la date de début.",
        ):
            y.clean()


class UserLockTests(TestCase):
    def test_is_locked_future_locked_until(self):
        u = User.objects.create_user("u1", password="x")
        u.locked_until = timezone.now() + timedelta(minutes=10)
        self.assertTrue(u.is_locked)

    def test_not_locked_when_expired(self):
        u = User.objects.create_user("u2", password="x")
        u.locked_until = timezone.now() - timedelta(minutes=1)
        self.assertFalse(u.is_locked)


class SchoolSettingsTests(TestCase):
    def test_defaults(self):
        school = make_school()
        s = SchoolSettings.objects.create(school=school)
        self.assertEqual(s.overpayment_policy, SchoolSettings.OverpaymentPolicy.REJECT)
        self.assertEqual(s.outflow_approval_threshold_usd, 0)
