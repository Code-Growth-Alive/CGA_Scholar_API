from django.core.cache import cache
from django.core.management import call_command
from django.test import TestCase, override_settings
from rest_framework.test import APIClient

from core.models import AuditLog
from saas.models import School, User

FAST_HASHERS = ["django.contrib.auth.hashers.MD5PasswordHasher"]
SEED_PASSWORD = "password@2026"


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class SuperAdminDashboardTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_demo", verbosity=0)

    def setUp(self):
        cache.clear()
        self.school = School.objects.get(name="École Démo CGA")
        self.client = APIClient()
        login = self.client.post(
            "/api/auth/login/",
            {"username": "admin", "password": SEED_PASSWORD},
            format="json",
        )
        self.assertEqual(login.status_code, 200, login.content)
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")

    def test_overview(self):
        resp = self.client.get("/api/dashboard/super-admin/")
        self.assertEqual(resp.status_code, 200, resp.content)
        data = resp.data
        self.assertEqual(data["schools"]["total"], 1)
        self.assertEqual(data["users"]["total"], 15)
        self.assertEqual(data["academic"]["staff"], 9)
        self.assertEqual(data["academic"]["students"], 5)
        self.assertEqual(data["academic"]["classes"], 3)
        self.assertEqual(data["subscriptions"]["active"], 1)
        self.assertEqual(data["treasury"]["cash_boxes"], 2)
        self.assertEqual(data["treasury"]["transactions"], 4)
        self.assertEqual(data["payroll"]["payslips"], 3)
        self.assertIn("rate", data["attendance"])
        self.assertIn("USD", data["treasury"]["inflow"])

    def test_overview_alias_and_school_filter(self):
        resp = self.client.get(
            f"/api/dashboard/super-admin/overview/?school={self.school.id}&days=7"
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["school_id"], str(self.school.id))
        self.assertEqual(resp.data["schools"]["total"], 1)

    def test_schools(self):
        resp = self.client.get("/api/dashboard/super-admin/schools/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["count"], 1)
        row = resp.data["results"][0]
        self.assertEqual(row["name"], "École Démo CGA")
        self.assertEqual(row["staff"], 9)
        self.assertEqual(row["students"], 5)
        self.assertEqual(row["classes"], 3)
        self.assertEqual(row["cash_boxes"], 2)
        self.assertEqual(row["subscription"]["plan"], "PRO")

    def test_users(self):
        resp = self.client.get("/api/dashboard/super-admin/users/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["total"], 15)
        self.assertEqual(resp.data["active"], 15)
        roles = {row["role"]: row["count"] for row in resp.data["by_role"]}
        self.assertEqual(roles["cga_admin"], 1)
        self.assertEqual(roles["director"], 1)
        self.assertEqual(roles["none"], 8)  # 3 enseignants + 5 élèves

    def test_subscriptions(self):
        resp = self.client.get("/api/dashboard/super-admin/subscriptions/")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["count"], 1)
        self.assertEqual(resp.data["active"], 1)
        self.assertEqual(resp.data["results"][0]["plan"], "PRO")

    def test_activity(self):
        AuditLog.objects.all().delete()
        AuditLog.objects.create(
            user=User.objects.get(username="admin"),
            school=self.school,
            action="LOGIN",
            entity="User",
            entity_id="1",
        )
        resp = self.client.get("/api/dashboard/super-admin/activity/?limit=5")
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["count"], 1)
        self.assertEqual(resp.data["results"][0]["action"], "LOGIN")

    def test_super_admin_only(self):
        cache.clear()
        director = APIClient()
        login = director.post(
            "/api/auth/login/",
            {"username": "directeur", "password": SEED_PASSWORD},
            format="json",
        )
        director.credentials(HTTP_AUTHORIZATION=f"Bearer {login.data['access']}")
        for path in (
            "/api/dashboard/super-admin/",
            "/api/dashboard/super-admin/schools/",
            "/api/dashboard/super-admin/users/",
            "/api/dashboard/super-admin/subscriptions/",
            "/api/dashboard/super-admin/activity/",
        ):
            self.assertEqual(director.get(path).status_code, 403, path)

    def test_requires_authentication(self):
        resp = APIClient().get("/api/dashboard/super-admin/")
        self.assertEqual(resp.status_code, 401)
