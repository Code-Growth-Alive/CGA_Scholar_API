"""Rôles par établissement et lecture des données de référence."""

from core.models import AuditLog
from saas.models import RoleDefinition, School, User, UserSchoolMembership

from .tests_roles import RoleTestBase

REFERENCE_ENDPOINTS = (
    "/api/directions/",
    "/api/school-years/",
    "/api/classes/",
)
# Données de référence financières : réservées aux rôles financiers.
FINANCE_REFERENCE_ENDPOINTS = (
    "/api/exchange-rates/",
    "/api/expense-categories/",
    "/api/fee-items/",
)


class ReferenceDataAccessTests(RoleTestBase):
    def test_every_staff_role_reads_reference_data(self):
        teacher = self._member("ens", None)
        users = [
            self.promoter, self.proviseur, self.directeur, self.prefet,
            self.cashier, self.accountant, teacher,
        ]
        for user in users:
            client = self.as_user(user)
            for path in REFERENCE_ENDPOINTS:
                resp = client.get(path, HTTP_X_SCHOOL_ID=str(self.school.id))
                self.assertEqual(resp.status_code, 200, f"{user.username} {path} {resp.content}")
            # sans établissement explicite (une seule affiliation)
            self.assertEqual(self.as_user(user).get("/api/school-years/").status_code, 200)

    def test_finance_reference_data_is_reserved_to_finance_roles(self):
        """Le directeur, le proviseur et les enseignants ne voient rien des finances."""
        teacher = self._member("ens", None)
        for user in (self.directeur, self.proviseur, teacher):
            client = self.as_user(user)
            for path in FINANCE_REFERENCE_ENDPOINTS:
                resp = client.get(path, HTTP_X_SCHOOL_ID=str(self.school.id))
                self.assertEqual(resp.status_code, 403, f"{user.username} {path}")
        for user in (self.promoter, self.cashier, self.accountant):
            client = self.as_user(user)
            for path in FINANCE_REFERENCE_ENDPOINTS:
                resp = client.get(path, HTTP_X_SCHOOL_ID=str(self.school.id))
                self.assertEqual(resp.status_code, 200, f"{user.username} {path} {resp.content}")

    def test_reference_permissions_listed_in_me(self):
        perms = self.as_user(self.directeur).get("/api/me/").data["permissions"]
        for code in ("directions.view", "school_years.view", "classes.view"):
            self.assertIn(code, perms)
        for code in perms:
            self.assertFalse(
                code.startswith(("fees.", "debts.", "exchange_rates.", "expense_categories.",
                                 "cashboxes.", "finance.", "transactions.", "payroll.")),
                f"permission financière accordée au directeur : {code}",
            )

    def test_reference_access_is_read_only(self):
        resp = self.as_user(self.directeur).post(
            "/api/directions/",
            {"school": self.school.id, "code": "X", "name": "X"},
            format="json",
        )
        self.assertEqual(resp.status_code, 403)

    def test_students_do_not_get_reference_data(self):
        resp = self.as_user(self.student_p).get("/api/exchange-rates/")
        self.assertEqual(resp.status_code, 403)


class SchoolRoleTests(RoleTestBase):
    def setUp(self):
        super().setUp()
        # Directeur dans l'école voisine, pour vérifier l'isolation.
        self.other_director = User.objects.create_user(
            "dir_voisin", "dv@x.test", "secret123", role=User.Role.DIRECTOR
        )
        UserSchoolMembership.objects.create(
            user=self.other_director, school=self.other_school,
            role=User.Role.DIRECTOR, is_primary=True,
        )

    def url(self, school=None, code=None, suffix=""):
        base = f"/api/schools/{(school or self.school).id}/roles/"
        return base + (f"{code}/" if code else "") + suffix

    def test_list_shows_effective_roles(self):
        resp = self.as_user(self.admin).get(self.url())
        self.assertEqual(resp.status_code, 200, resp.content)
        by_code = {row["code"]: row for row in resp.data}
        self.assertEqual(by_code["director"]["scope"], "global")
        self.assertIn("cga_admin", by_code)
        # le proviseur (users.view) lit, sans voir le rôle administrateur
        resp = self.as_user(self.proviseur).get(self.url())
        self.assertEqual(resp.status_code, 200)
        self.assertNotIn("cga_admin", {row["code"] for row in resp.data})
        # le caissier n'a ni users.view ni roles.manage
        self.assertEqual(self.as_user(self.cashier).get(self.url()).status_code, 403)

    def test_override_applies_only_to_that_school(self):
        self.assertEqual(self.as_user(self.directeur).get("/api/users/").status_code, 403)
        resp = self.as_user(self.admin).patch(
            self.url(code="director"),
            {"permissions": sorted(
                set(self.as_user(self.admin).get(self.url(code="director")).data["permissions"])
                | {"users.view"}
            )},
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["scope"], "override")
        self.assertTrue(resp.data["is_customized"])
        self.assertNotIn("users.view", resp.data["default_permissions"])

        self.assertEqual(self.as_user(self.directeur).get("/api/users/").status_code, 200)
        self.assertIn("users.view", self.as_user(self.directeur).get("/api/me/").data["permissions"])
        # l'école voisine garde la définition globale
        self.assertEqual(self.as_user(self.other_director).get("/api/users/").status_code, 403)
        self.assertNotIn(
            "users.view", RoleDefinition.objects.get(code="director", school=None).permissions
        )
        self.assertTrue(AuditLog.objects.filter(action="role_update", entity_id="director").exists())

        # retour à la définition globale
        reset = self.as_user(self.admin).post(self.url(code="director", suffix="reset/"))
        self.assertEqual(reset.status_code, 200, reset.content)
        self.assertEqual(reset.data["scope"], "global")
        self.assertEqual(self.as_user(self.directeur).get("/api/users/").status_code, 403)

    def test_disable_role_in_one_school(self):
        self.as_user(self.admin).patch(self.url(code="cashier"), {"is_active": False}, format="json")
        resp = self.payment(self.cashier)
        self.assertEqual(resp.status_code, 403)
        delete = self.as_user(self.admin).delete(self.url(code="cashier"))
        self.assertEqual(delete.status_code, 204)
        self.assertEqual(self.payment(self.cashier).status_code, 201)

    def test_school_specific_role(self):
        created = self.as_user(self.admin).post(
            self.url(),
            {"code": "secretaire", "name": "Secrétaire",
             "permissions": ["students.view", "enrollments.view"]},
            format="json",
        )
        self.assertEqual(created.status_code, 201, created.content)
        self.assertEqual(created.data["scope"], "school")

        user = User.objects.create_user("secr", "secr@x.test", "secret123")
        member = self.as_user(self.admin).post(
            f"/api/schools/{self.school.id}/memberships/",
            {"user": user.id, "role": "secretaire"},
            format="json",
        )
        self.assertEqual(member.status_code, 201, member.content)
        self.assertEqual(member.data["role_display"], "Secrétaire")
        self.assertEqual(self.as_user(user).get("/api/students/").status_code, 200)

        # inconnu dans l'école voisine
        other = self.as_user(self.admin).post(
            f"/api/schools/{self.other_school.id}/memberships/",
            {"user": user.id, "role": "secretaire"},
            format="json",
        )
        self.assertEqual(other.status_code, 400, other.content)

        # suppression refusée tant que le rôle est attribué
        self.assertEqual(self.as_user(self.admin).delete(self.url(code="secretaire")).status_code, 400)

    def test_cannot_shadow_global_code_on_create(self):
        resp = self.as_user(self.admin).post(
            self.url(), {"code": "cashier", "name": "Caissier bis"}, format="json"
        )
        self.assertEqual(resp.status_code, 400)

    def test_school_role_manager_cannot_escalate(self):
        # l'administrateur délègue la gestion des rôles au promoteur de cette école
        promoter_perms = self.as_user(self.admin).get(self.url(code="promoter")).data["permissions"]
        self.as_user(self.admin).patch(
            self.url(code="promoter"),
            {"permissions": promoter_perms + ["roles.manage"]},
            format="json",
        )
        client = self.as_user(self.promoter)
        # retirer une permission : autorisé
        cashier_perms = client.get(self.url(code="cashier")).data["permissions"]
        ok = client.patch(
            self.url(code="cashier"),
            {"permissions": [p for p in cashier_perms if p != "sync.use"]},
            format="json",
        )
        self.assertEqual(ok.status_code, 200, ok.content)
        # conserver une permission qu'il n'a pas (finance.inflow) : autorisé
        self.assertIn("finance.inflow", ok.data["permissions"])
        # accorder une permission qu'il n'a pas : refusé
        escalate = client.patch(
            self.url(code="cashier"),
            {"permissions": ok.data["permissions"] + ["users.manage"]},
            format="json",
        )
        self.assertEqual(escalate.status_code, 400, escalate.content)
        # se retirer la gestion des rôles : refusé
        lockout = client.patch(
            self.url(code="promoter"), {"permissions": promoter_perms}, format="json"
        )
        self.assertEqual(lockout.status_code, 400, lockout.content)
        # rôle administrateur et autres écoles : hors de portée
        self.assertEqual(client.patch(self.url(code="cga_admin"), {"is_active": False},
                                      format="json").status_code, 404)
        self.assertEqual(client.get(self.url(school=self.other_school)).status_code, 403)
        # les définitions globales restent réservées à l'administrateur
        self.assertEqual(
            client.patch("/api/roles/cashier/", {"name": "X"}, format="json").status_code, 403
        )

    def test_promoter_cannot_manage_roles_by_default(self):
        resp = self.as_user(self.promoter).patch(
            self.url(code="cashier"), {"permissions": []}, format="json"
        )
        self.assertEqual(resp.status_code, 403)

    def test_unknown_school_and_permission(self):
        self.assertEqual(
            self.as_user(self.admin).get("/api/schools/999999/roles/").status_code, 404
        )
        resp = self.as_user(self.admin).patch(
            self.url(code="cashier"), {"permissions": ["n_existe.pas"]}, format="json"
        )
        self.assertEqual(resp.status_code, 400)

    def test_global_roles_endpoint_hides_overrides(self):
        self.as_user(self.admin).patch(self.url(code="director"), {"name": "Chef de section"},
                                       format="json")
        rows = self.as_user(self.admin).get("/api/roles/").data
        rows = rows.get("results", rows) if isinstance(rows, dict) else rows
        directors = [row for row in rows if row["code"] == "director"]
        self.assertEqual(len(directors), 1)
        self.assertEqual(directors[0]["name"], "Directeur")
        # libellé adapté dans cette école
        me = self.as_user(self.directeur).get("/api/me/").data
        self.assertEqual(me["role_display"], "Chef de section")
        self.assertIsNotNone(School.objects.get(pk=self.school.pk))
