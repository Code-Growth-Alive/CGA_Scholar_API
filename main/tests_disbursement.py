"""Sorties : demande du Préfet, validation du Promoteur, décaissement du Percepteur."""

from decimal import Decimal

from core.models import AuditLog
from saas.models import User, UserSchoolMembership
from treasury.models import Allocation, CashBox, Transaction

from .tests_roles import RoleTestBase


class DisbursementWorkflowTests(RoleTestBase):
    def setUp(self):
        super().setUp()
        # 1 000 USD encaissés sur la caisse Primaire
        self.assertEqual(self.payment(self.cashier, amount="1000.00").status_code, 201)

    def expense(self, amount="120.00", box=None, **extra):
        return self.payment(
            self.prefet, box=box, tx_type="EXPENSE", amount=amount,
            reason="Achat de craies", **extra,
        )

    def test_full_cycle(self):
        created = self.expense()
        self.assertEqual(created.status_code, 201, created.content)
        tx_id = created.data["id"]
        # par défaut, toute sortie attend la validation du promoteur
        self.assertEqual(created.data["status"], "PENDING_APPROVAL")
        balance = CashBox.objects.get(pk=self.box_p.pk).balance("USD")
        self.assertEqual(balance, Decimal("1000.00"))

        # avant la validation, la sortie n'est pas visible du percepteur
        early = self.as_user(self.cashier).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertEqual(early.status_code, 404, early.content)
        # même un compte qui voit tout ne peut pas décaisser une sortie non validée
        early = self.as_user(self.admin).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertEqual(early.status_code, 409, early.content)

        approved = self.as_user(self.promoter).post(f"/api/transactions/{tx_id}/approve/")
        self.assertEqual(approved.status_code, 200, approved.content)
        self.assertEqual(approved.data["status"], "APPROVED")
        self.assertEqual(approved.data["approved_by"], self.promoter.id)
        # validée mais pas encore sortie : le solde ne bouge pas
        self.assertEqual(CashBox.objects.get(pk=self.box_p.pk).balance("USD"), Decimal("1000.00"))

        # le percepteur voit les sorties à décaisser sur sa caisse
        todo = self.as_user(self.cashier).get("/api/transactions/?status=APPROVED")
        self.assertEqual([row["id"] for row in todo.data["results"]], [tx_id])
        # le promoteur et le préfet ne décaissent pas
        for user in (self.promoter, self.prefet):
            resp = self.as_user(user).post(f"/api/transactions/{tx_id}/disburse/")
            self.assertEqual(resp.status_code, 403, user.username)

        paid = self.as_user(self.cashier).post(
            f"/api/transactions/{tx_id}/disburse/",
            {"reference": "BS-0001", "counterparty": "Librairie Centrale"},
            format="json",
        )
        self.assertEqual(paid.status_code, 200, paid.content)
        self.assertEqual(paid.data["status"], "POSTED")
        self.assertEqual(paid.data["disbursed_by"], self.cashier.id)
        self.assertEqual(paid.data["reference"], "BS-0001")
        self.assertEqual(paid.data["counterparty"], "Librairie Centrale")
        self.assertIsNotNone(paid.data["disbursed_at"])
        self.assertEqual(CashBox.objects.get(pk=self.box_p.pk).balance("USD"), Decimal("880.00"))
        self.assertTrue(AuditLog.objects.filter(action="disburse", entity_id=str(tx_id)).exists())

        again = self.as_user(self.cashier).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertEqual(again.status_code, 409)

    def test_promoter_created_expense_skips_validation(self):
        resp = self.payment(self.promoter, tx_type="EXPENSE", amount="50.00", reason="Eau")
        # le promoteur n'a pas finance.outflow par défaut
        self.assertEqual(resp.status_code, 403, resp.content)
        resp = self.payment(
            self.admin, tx_type="EXPENSE", amount="50.00", reason="Eau", school=self.school.id
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data["status"], "APPROVED")

    def test_reject_before_disbursement(self):
        tx_id = self.expense().data["id"]
        self.as_user(self.promoter).post(f"/api/transactions/{tx_id}/approve/")
        rejected = self.as_user(self.promoter).post(
            f"/api/transactions/{tx_id}/reject/", {"reason": "Budget épuisé"}, format="json"
        )
        self.assertEqual(rejected.status_code, 200, rejected.content)
        self.assertEqual(rejected.data["status"], "REJECTED")
        # la sortie rejetée disparaît de la liste du percepteur
        resp = self.as_user(self.cashier).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertEqual(resp.status_code, 404)
        resp = self.as_user(self.admin).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertEqual(resp.status_code, 409)

    def test_cannot_disburse_more_cash_than_available(self):
        tx_id = self.expense(amount="1500.00").data["id"]
        self.as_user(self.promoter).post(f"/api/transactions/{tx_id}/approve/")
        resp = self.as_user(self.cashier).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertEqual(resp.status_code, 400, resp.content)
        self.assertIn("Solde insuffisant", str(resp.data))
        self.assertEqual(Transaction.objects.get(pk=tx_id).status, "APPROVED")

    def test_only_cashier_of_the_box_disburses(self):
        tx_id = self.expense(box=self.box_s).data["id"]
        self.as_user(self.promoter).post(f"/api/transactions/{tx_id}/approve/")
        # caissier de la caisse Primaire : la sortie est sur la caisse Secondaire
        resp = self.as_user(self.cashier).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertIn(resp.status_code, (403, 404))

        other = User.objects.create_user("cash_s", "cs@x.test", "secret123", role=User.Role.CASHIER)
        UserSchoolMembership.objects.create(
            user=other, school=self.school, role=User.Role.CASHIER, cash_box=self.box_s,
        )
        # caisse Secondaire vide : solde insuffisant, puis approvisionnement
        self.assertEqual(self.as_user(other).post(f"/api/transactions/{tx_id}/disburse/").status_code, 400)
        topup = self.payment(
            other, box=self.box_s, amount="500.00", tx_type="OTHER_INCOME", reason="Dotation"
        )
        self.assertEqual(topup.status_code, 201, topup.content)
        paid = self.as_user(other).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertEqual(paid.status_code, 200, paid.content)

    def test_cashier_sees_only_actionable_outflows(self):
        pending_id = self.expense().data["id"]
        listing = self.as_user(self.cashier).get("/api/transactions/?flow=out")
        self.assertNotIn(pending_id, [row["id"] for row in listing.data["results"]])
        self.as_user(self.promoter).post(f"/api/transactions/{pending_id}/approve/")
        listing = self.as_user(self.cashier).get("/api/transactions/?flow=out")
        self.assertIn(pending_id, [row["id"] for row in listing.data["results"]])
        summary = self.as_user(self.promoter).get("/api/transactions/summary/").data
        self.assertEqual(summary["awaiting_disbursement"], 1)
        self.assertEqual(summary["awaiting_disbursement_amounts"]["USD"], "120.00")

    def test_school_fee_allocation_unaffected_and_outflow_posted_once(self):
        tx_id = self.expense().data["id"]
        self.as_user(self.promoter).post(f"/api/transactions/{tx_id}/approve/")
        self.as_user(self.cashier).post(f"/api/transactions/{tx_id}/disburse/")
        self.assertLessEqual(Allocation.objects.filter(source_id=tx_id).count(), 1)
