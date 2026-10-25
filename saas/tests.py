from datetime import date, timedelta

from django.test import TestCase, override_settings
from django.utils import timezone
from rest_framework.test import APIClient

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


class AuthFlowTests(TestCase):
    def setUp(self):
        from django.core.cache import cache

        cache.clear()
        self.client = APIClient()
        self.user = User.objects.create_user(
            "alice", email="alice@example.com", password="secret123",
            role=User.Role.DIRECTOR, is_active=True,
        )

    def test_login_by_username_and_email(self):
        for identifier in ("alice", "alice@example.com"):
            resp = self.client.post(
                "/api/auth/login/", {"username": identifier, "password": "secret123"}
            )
            self.assertEqual(resp.status_code, 200, resp.content)
            self.assertIn("access", resp.data)
            self.assertIn("refresh", resp.data)
            self.assertEqual(resp.data["user"]["role"], User.Role.DIRECTOR)

    def test_login_wrong_password_increments_and_locks(self):
        for _ in range(4):
            resp = self.client.post(
                "/api/auth/login/", {"username": "alice", "password": "bad"}
            )
            self.assertEqual(resp.status_code, 401)
        resp = self.client.post(
            "/api/auth/login/", {"username": "alice", "password": "bad"}
        )
        self.assertEqual(resp.status_code, 401)
        self.user.refresh_from_db()
        self.assertIsNotNone(self.user.locked_until)
        resp = self.client.post(
            "/api/auth/login/", {"username": "alice", "password": "secret123"}
        )
        self.assertEqual(resp.status_code, 401)
        self.assertIn("verrouill", str(resp.content).lower())

    def test_inactive_user_cannot_login(self):
        self.user.is_active = False
        self.user.save(update_fields=["is_active"])
        resp = self.client.post(
            "/api/auth/login/", {"username": "alice", "password": "secret123"}
        )
        self.assertEqual(resp.status_code, 401)

    @override_settings(REGISTRATION_AUTO_ACTIVATE=True)
    def test_register_then_login(self):
        resp = self.client.post(
            "/api/auth/register/",
            {
                "username": "bob", "email": "bob@example.com",
                "password": "strongpass123", "password_confirm": "strongpass123",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        resp = self.client.post(
            "/api/auth/login/", {"username": "bob", "password": "strongpass123"}
        )
        self.assertEqual(resp.status_code, 200, resp.content)

    def test_register_requires_activation_by_default(self):
        resp = self.client.post(
            "/api/auth/register/",
            {
                "username": "carol", "email": "carol@example.com",
                "password": "strongpass123", "password_confirm": "strongpass123",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        user = User.objects.get(username="carol")
        self.assertFalse(user.is_active)
        resp = self.client.post(
            "/api/auth/login/", {"username": "carol", "password": "strongpass123"}
        )
        self.assertEqual(resp.status_code, 401)

    def test_register_password_mismatch_rejected(self):
        resp = self.client.post(
            "/api/auth/register/",
            {
                "username": "dave", "email": "dave@example.com",
                "password": "strongpass123", "password_confirm": "otherpass123",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 400)

    def _login(self):
        resp = self.client.post(
            "/api/auth/login/", {"username": "alice", "password": "secret123"}
        )
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {resp.data['access']}")
        return resp.data

    def test_change_password(self):
        self._login()
        resp = self.client.post(
            "/api/auth/change-password/",
            {
                "old_password": "secret123",
                "new_password": "newsecret123",
                "new_password_confirm": "newsecret123",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("newsecret123"))

    @override_settings(DEBUG=True)
    def test_forgot_and_reset_password(self):
        resp = self.client.post(
            "/api/auth/forgot-password/", {"email": "alice@example.com"}
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        uid = resp.data["uid"]
        token = resp.data["token"]
        resp = self.client.post(
            "/api/auth/reset-password/",
            {
                "uid": uid, "token": token,
                "new_password": "resetpass123",
                "new_password_confirm": "resetpass123",
            },
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("resetpass123"))

    def test_forgot_password_unknown_is_generic(self):
        resp = self.client.post(
            "/api/auth/forgot-password/", {"email": "nobody@example.com"}
        )
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("uid", resp.data)

    def test_admin_reset_password(self):
        self._login()
        resp = self.client.post(
            f"/api/users/{self.user.id}/reset-password/",
            {"new_password": "adminreset123"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.user.refresh_from_db()
        self.assertTrue(self.user.check_password("adminreset123"))

    def test_me_patch_cannot_escalate_role(self):
        self._login()
        resp = self.client.patch(
            "/api/me/", {"role": User.Role.PROMOTER, "first_name": "Alicia"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.user.refresh_from_db()
        self.assertEqual(self.user.role, User.Role.DIRECTOR)
        self.assertEqual(self.user.first_name, "Alicia")
