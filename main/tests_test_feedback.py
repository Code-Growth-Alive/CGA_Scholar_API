"""Corrections issues du rapport de test du 07/12/2026 (tâches backend B1 à B9)."""

from datetime import date
from decimal import Decimal
from unittest import mock

from django.core import mail
from django.test import override_settings

from core.models import ApprovalRequest, AuditLog
from fees.models import FeeScale, Installment, StudentDebt
from saas.models import Plan, RoleDefinition, SchoolSettings, SchoolYear, Subscription
from treasury.models import Allocation, ExchangeRate, Transaction

from .tests_roles import FAST_HASHERS, TODAY, YEAR_END, YEAR_START, RoleTestBase


@override_settings(PASSWORD_HASHERS=FAST_HASHERS)
class FeedbackTests(RoleTestBase):
    def _usd_debt(self, amount="300.00"):
        return StudentDebt.objects.create(
            student=self.student_p, fee_item=self.fee, school_year=self.year,
            amount_due=Decimal(amount), currency="USD",
        )

    # -- B1 / B2 : les e-mails ne bloquent plus les requêtes ---------------
    def test_outflow_request_is_created_once_even_if_smtp_fails(self):
        """Demande de sortie du préfet : créée une fois, même si l'envoi échoue."""
        with mock.patch("core.notifications.send_mail", side_effect=TimeoutError("smtp")):
            with self.assertLogs("core.notifications", level="WARNING"):
                with self.captureOnCommitCallbacks(execute=True):
                    resp = self.payment(
                        self.prefet, tx_type="EXPENSE", amount="120.00", reason="Craies",
                        idempotency_key="sortie-1",
                    )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data["status"], "PENDING_APPROVAL")
        again = self.payment(
            self.prefet, tx_type="EXPENSE", amount="120.00", reason="Craies",
            idempotency_key="sortie-1",
        )
        self.assertEqual(again.data["id"], resp.data["id"])
        self.assertEqual(Transaction.objects.filter(type="EXPENSE").count(), 1)

    def test_account_creation_returns_password_without_waiting_for_mail(self):
        with mock.patch("core.notifications.send_mail", side_effect=TimeoutError("smtp")):
            with self.assertLogs("core.notifications", level="WARNING"):
                with self.captureOnCommitCallbacks(execute=True):
                    resp = self.as_user(self.admin).post(
                        "/api/users/",
                        {"username": "nouveau", "email": "nouveau@x.test",
                         "role": "director", "school": self.school.id},
                        format="json",
                    )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertTrue(resp.data["initial_password"])

    # -- B3 : paiement en CDF sur une dette en USD -------------------------
    def test_cdf_payment_is_converted_and_applied_to_usd_debt(self):
        debt = self._usd_debt()
        ExchangeRate.objects.create(
            school=self.school, date=TODAY, source_currency="USD",
            target_currency="CDF", rate=Decimal("2850"),
        )
        usd = self.payment(self.cashier, amount="10.00")
        self.assertEqual(usd.status_code, 201, usd.content)
        cdf = self.payment(self.cashier, amount="28500.00", currency="CDF")
        self.assertEqual(cdf.status_code, 201, cdf.content)
        self.assertEqual(cdf.data["applied_currency"], "USD")
        self.assertEqual(Decimal(cdf.data["applied_amount"]), Decimal("10.00"))
        self.assertIsNotNone(cdf.data["exchange_rate"])

        debt.refresh_from_db()
        self.assertEqual(debt.amount_paid, Decimal("20.00"))
        self.assertEqual(debt.remaining, Decimal("280.00"))
        self.assertEqual(debt.solvency_status, "PARTIAL")

        listed = self.as_user(self.promoter).get(f"/api/debts/{debt.id}/")
        self.assertEqual(Decimal(listed.data["amount_paid"]), Decimal("20.00"))
        outstanding = self.as_user(self.promoter).get("/api/debts/", {"outstanding": "true"})
        self.assertEqual(outstanding.data["count"], 1)

        # Encaissée dans la caisse en CDF et affectée (personnel / fonctionnement).
        self.assertEqual(self.box_p.balance("CDF"), Decimal("28500.00"))
        allocated = sum(
            a.amount for a in Allocation.objects.filter(source_id=cdf.data["id"])
        )
        self.assertEqual(allocated, Decimal("28500.00"))
        report = self.as_user(self.promoter).get(
            "/api/finance/revenue-allocation/", {"currency": "CDF"}
        )
        self.assertEqual(report.status_code, 200, report.content)
        self.assertEqual(
            Decimal(str(report.data["reconciliation"]["collected"])), Decimal("28500.00")
        )
        self.assertEqual(
            Decimal(str(report.data["reconciliation"]["allocated"])), Decimal("28500.00")
        )

    def test_cdf_payment_without_rate_is_refused(self):
        self._usd_debt()
        resp = self.payment(self.cashier, amount="28500.00", currency="CDF")
        self.assertEqual(resp.status_code, 400, resp.content)
        self.assertIn("taux", str(resp.data).lower())
        self.assertFalse(Transaction.objects.filter(currency="CDF").exists())

    def test_inverse_rate_is_used_when_only_cdf_to_usd_exists(self):
        debt = self._usd_debt()
        ExchangeRate.objects.create(
            school=self.school, date=TODAY, source_currency="CDF",
            target_currency="USD", rate=Decimal("0.0004"),
        )
        resp = self.payment(self.cashier, amount="25000.00", currency="CDF")
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(debt.amount_paid, Decimal("10.00"))

    # -- B4 : règles de l'école, largeur de papier -------------------------
    def test_school_rules_accept_empty_paper_width_for_standard_formats(self):
        row = SchoolSettings.objects.get(school=self.school)
        client = self.as_user(self.promoter)
        for size, width in (("THERMAL_80", "80.00"), ("A4", "210.00"), ("A5", "148.00")):
            resp = client.patch(
                f"/api/settings/{row.id}/",
                {"paper_size": size, "paper_width_mm": None, "outflow_approval_threshold_usd": "400"},
                format="json",
            )
            self.assertEqual(resp.status_code, 200, resp.content)
            self.assertEqual(resp.data["paper_width_mm"], width)
        custom = client.patch(
            f"/api/settings/{row.id}/", {"paper_size": "CUSTOM", "paper_width_mm": None},
            format="json",
        )
        self.assertEqual(custom.status_code, 400, custom.content)
        self.assertIn("paper_width_mm", custom.data)
        ok = client.patch(
            f"/api/settings/{row.id}/", {"paper_size": "CUSTOM", "paper_width_mm": "100"},
            format="json",
        )
        self.assertEqual(ok.status_code, 200, ok.content)

    def test_school_rules_are_saved_atomically_and_audited(self):
        row = SchoolSettings.objects.get(school=self.school)
        client = self.as_user(self.promoter)
        refused = client.patch(
            f"/api/settings/{row.id}/",
            {"revenue_split_personnel": "70", "outflow_approval_threshold_usd": "-1"},
            format="json",
        )
        self.assertEqual(refused.status_code, 400)
        self.assertFalse(AuditLog.objects.filter(entity="AllocationRule").exists())
        saved = client.patch(
            f"/api/settings/{row.id}/",
            {"revenue_split_personnel": "70", "outflow_approval_threshold_usd": "300"},
            format="json",
        )
        self.assertEqual(saved.status_code, 200, saved.content)
        self.assertTrue(AuditLog.objects.filter(entity="SchoolSettings", action="update").exists())
        self.assertTrue(AuditLog.objects.filter(entity="AllocationRule").exists())

    # -- B5 : copie des barèmes -------------------------------------------
    def test_copy_fee_scales_with_increase(self):
        scale = FeeScale.objects.create(
            fee_item=self.fee, school_class=self.class_p, school_year=self.year,
            amount=Decimal("50.00"), currency="USD",
        )
        for rank in (1, 2, 3):
            Installment.objects.create(
                fee_scale=scale, rank=rank, due_date=date(YEAR_START.year, 9 + rank, 1),
                amount=Decimal("16.67") if rank < 3 else Decimal("16.66"),
            )
        new_year = SchoolYear.objects.create(
            school=self.school, name="suivante",
            start_date=date(YEAR_START.year + 1, 8, 1), end_date=date(YEAR_END.year + 1, 7, 31),
        )
        resp = self.as_user(self.promoter).post(
            f"/api/school-years/{new_year.id}/copy-fee-scales/",
            {"from_year": self.year.id, "augmentation_pct": "10"},
            format="json",
        )
        self.assertEqual(resp.status_code, 200, resp.content)
        self.assertEqual(resp.data["copied"], 1)
        copy = FeeScale.objects.get(school_year=new_year)
        self.assertEqual(copy.amount, Decimal("55.00"))
        installments = list(copy.installments.all())
        self.assertEqual(len(installments), 3)
        self.assertEqual(sum(i.amount for i in installments), Decimal("55.00"))
        self.assertEqual(installments[0].due_date.year, YEAR_START.year + 1)
        self.assertTrue(AuditLog.objects.filter(action="copy_fee_scales").exists())

    def test_year_creation_with_copy_is_all_or_nothing(self):
        FeeScale.objects.create(
            fee_item=self.fee, school_class=self.class_p, school_year=self.year,
            amount=Decimal("40.00"), currency="USD",
        )
        payload = {
            "school": self.school.id,
            "start_date": str(date(YEAR_START.year + 1, 8, 1)),
            "end_date": str(date(YEAR_END.year + 1, 7, 31)),
        }
        bad = self.as_user(self.promoter).post(
            "/api/school-years/", {**payload, "copy_fee_scales_from": 999999}, format="json"
        )
        self.assertEqual(bad.status_code, 400, bad.content)
        self.assertEqual(SchoolYear.objects.filter(school=self.school).count(), 1)
        good = self.as_user(self.promoter).post(
            "/api/school-years/", {**payload, "copy_fee_scales_from": self.year.id}, format="json"
        )
        self.assertEqual(good.status_code, 201, good.content)
        self.assertTrue(FeeScale.objects.filter(school_year_id=good.data["id"]).exists())

    # -- B6 : abonnement sans date de fin ----------------------------------
    def test_subscription_end_date_is_optional(self):
        plan = Plan.objects.create(code="std", name="Standard", billing_cycle="yearly")
        resp = self.as_user(self.admin).post(
            "/api/subscriptions/",
            {"school": self.school.id, "plan": plan.id, "start_date": "2026-09-01", "end_date": None},
            format="json",
        )
        self.assertEqual(resp.status_code, 201, resp.content)
        self.assertEqual(resp.data["end_date"], "2027-08-31")
        monthly = self.as_user(self.admin).post(
            "/api/subscriptions/",
            {"school": self.school.id, "plan": plan.id, "start_date": "2026-01-31",
             "billing_cycle": "monthly"},
            format="json",
        )
        self.assertEqual(monthly.status_code, 201, monthly.content)
        self.assertEqual(monthly.data["end_date"], "2026-02-27")
        self.assertEqual(Subscription.objects.count(), 2)

    # -- B7 : journal d'audit complet et lisible ---------------------------
    def test_sensitive_writes_are_audited_with_readable_details(self):
        client = self.as_user(self.promoter)
        debt = self._usd_debt()
        client.post(f"/api/debts/{debt.id}/discount/",
                    {"discount_amount": "20", "discount_reason": "Fratrie"}, format="json")
        client.patch(f"/api/classes/{self.class_p.id}/", {"name": "5e A"}, format="json")
        client.post("/api/fee-scales/", {
            "fee_item": self.fee.id, "school_class": self.class_p.id,
            "school_year": self.year.id, "amount": "40", "currency": "USD",
        }, format="json")
        client.patch(f"/api/schools/{self.school.id}/", {"address": "Av. Lumumba 1"}, format="json")

        admin = self.as_user(self.admin)
        admin.post(f"/api/platform/schools/{self.school.id}/promoter/",
                   {"username": "promo2", "email": "promo2@x.test"}, format="json")
        admin.patch(f"/api/platform/schools/{self.school.id}/owner/",
                    {"owner": self.promoter.id}, format="json")
        admin.post("/api/roles/", {"code": "secretaire", "name": "Secrétaire",
                                    "permissions": ["students.view"]}, format="json")
        admin.post("/api/schools/", {"name": "École Neuve"}, format="json")

        logs = AuditLog.objects.all()
        school_logs = logs.filter(school=self.school)
        self.assertTrue(school_logs.filter(entity="StudentDebt", action="discount").exists())
        self.assertTrue(school_logs.filter(entity="Class", action="update").exists())
        self.assertTrue(school_logs.filter(entity="FeeScale", action="create").exists())
        self.assertTrue(school_logs.filter(entity="School", action="update").exists())
        self.assertTrue(school_logs.filter(entity="User", action="create").exists())
        self.assertTrue(school_logs.filter(action="owner_change").exists())
        self.assertTrue(logs.filter(entity="RoleDefinition", action="create").exists())
        self.assertTrue(logs.filter(entity="School", action="create").exists())

        listing = client.get("/api/audit/")
        self.assertEqual(listing.status_code, 200, listing.content)
        rows = listing.data["results"]
        self.assertTrue(rows)
        for row in rows:
            self.assertTrue(row["summary"])
            self.assertNotIn("[object", row["summary"])
            for change in row["changes"]:
                self.assertIsInstance(change["after"], str)
        discount = next(r for r in rows if r["action"] == "discount")
        self.assertEqual(discount["action_display"], "Remise")
        self.assertEqual(discount["user_name"], self.promoter.username)

    # -- B8 : une seule demande d'annulation par pièce ---------------------
    def test_reversal_cannot_be_requested_twice(self):
        payment = self.payment(self.cashier, amount="30.00")
        client = self.as_user(self.cashier)
        url = f"/api/transactions/{payment.data['id']}/reverse/"
        first = client.post(url, {"reason": "Erreur"}, format="json")
        self.assertEqual(first.status_code, 202, first.content)
        second = client.post(url, {"reason": "Erreur"}, format="json")
        self.assertEqual(second.status_code, 409, second.content)
        self.assertEqual(
            second.data["approval_request"]["id"], first.data["approval_request"]["id"]
        )
        self.assertEqual(
            ApprovalRequest.objects.filter(action="reverse", status="PENDING").count(), 1
        )
        listed = client.get(f"/api/transactions/{payment.data['id']}/")
        self.assertEqual(listed.data["pending_reversal"], first.data["approval_request"]["id"])

    # -- B9 : le directeur ne voit rien des finances -----------------------
    def test_director_role_has_no_finance_permission(self):
        perms = set(RoleDefinition.objects.get(code="director", school__isnull=True).permissions)
        self.assertFalse({p for p in perms if p.startswith(("fees.", "exchange_rates.",
                                                             "expense_categories."))})
        me = self.as_user(self.directeur).get("/api/me/")
        self.assertNotIn("fees.view", me.data["permissions"])
        self.assertEqual(self.as_user(self.directeur).get("/api/fee-items/").status_code, 403)
        self.assertEqual(self.as_user(self.directeur).get("/api/debts/").status_code, 403)
