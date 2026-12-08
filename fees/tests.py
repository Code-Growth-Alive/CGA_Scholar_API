from datetime import date
from decimal import Decimal

from django.db import IntegrityError
from django.test import TestCase
from django.utils import timezone

from academic.models import Class, Direction, Student
from saas.models import School, SchoolYear, User
from treasury.models import CashBox, Transaction

from .models import FeeItem, FeeScale, Installment, StudentDebt


class FeesFixture(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("dir", password="x", role=User.Role.DIRECTOR)
        self.school = School.objects.create(name="L'Amitié")
        self.year = SchoolYear.objects.create(
            school=self.school, name="2026-2027",
            start_date=date(2026, 9, 1), end_date=date(2027, 6, 30), is_active=True,
        )
        self.direction = Direction.objects.create(
            school=self.school, code=Direction.Code.PRIMARY, name="Primary"
        )
        self.klass = Class.objects.create(name="5e", direction=self.direction)
        self.student = Student.objects.create_user(
            "kaleb", password="x", school=self.school
        )
        self.item = FeeItem.objects.create(
            school=self.school, created_by=self.user, label="Tuition"
        )
        self.box = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="P", label="Primary box", direction=self.direction,
        )

    def make_debt(self, amount="100.00"):
        return StudentDebt.objects.create(
            student=self.student, fee_item=self.item, school_year=self.year,
            amount_due=Decimal(amount), currency="USD", created_by=self.user,
        )

    def pay(self, amount, number):
        return Transaction.objects.create(
            school=self.school, created_by=self.user, cash_box=self.box,
            type=Transaction.Type.STUDENT_PAYMENT, number=number,
            amount=Decimal(amount), currency="USD",
            student=self.student, fee_item=self.item,
        )


class StudentDebtTests(FeesFixture):
    def test_debt_unique_per_student_item_year(self):
        self.make_debt()
        with self.assertRaises(IntegrityError):
            self.make_debt()

    def test_solvency_unpaid_partial_paid(self):
        debt = self.make_debt("100.00")
        self.assertEqual(debt.solvency_status, "UNPAID")
        self.pay("40.00", "REC-P-2026-000001")
        debt.refresh_from_db()
        self.assertEqual(debt.amount_paid, Decimal("40.00"))
        self.assertEqual(debt.solvency_status, "PARTIAL")
        self.assertEqual(debt.remaining, Decimal("60.00"))
        self.pay("60.00", "REC-P-2026-000002")
        debt.refresh_from_db()
        self.assertEqual(debt.solvency_status, "PAID")
        self.assertEqual(debt.remaining, Decimal("0.00"))

    def test_discount_reduces_net_due(self):
        debt = self.make_debt("100.00")
        debt.discount_amount = Decimal("10.00")
        self.assertEqual(debt.net_due, Decimal("90.00"))

    def test_other_currency_payments_are_converted(self):
        """Un paiement en CDF est imputé sur la dette USD au taux du jour (A23)."""
        from django.core.exceptions import ValidationError

        from treasury.models import ExchangeRate

        debt = self.make_debt("100.00")
        payment = dict(
            school=self.school, created_by=self.user, cash_box=self.box,
            type=Transaction.Type.STUDENT_PAYMENT, number="REC-P-2026-000009",
            amount=Decimal("50000.00"), currency="CDF",
            student=self.student, fee_item=self.item,
        )
        with self.assertRaises(ValidationError):  # aucun taux : refus explicite
            Transaction.objects.create(**payment)
        ExchangeRate.objects.create(
            school=self.school, date=timezone.localdate(), source_currency="USD",
            target_currency="CDF", rate=Decimal("2500"),
        )
        tx = Transaction.objects.create(**payment)
        self.assertEqual(tx.applied_amount, Decimal("20.00"))
        self.assertEqual(tx.applied_currency, "USD")
        debt.refresh_from_db()
        self.assertEqual(debt.amount_paid, Decimal("20.00"))


class FeeScaleTests(FeesFixture):
    def test_scale_unique_per_item_class_year(self):
        FeeScale.objects.create(
            fee_item=self.item, school_class=self.klass, school_year=self.year,
            amount=Decimal("100.00"), currency="USD",
        )
        with self.assertRaises(IntegrityError):
            FeeScale.objects.create(
                fee_item=self.item, school_class=self.klass, school_year=self.year,
                amount=Decimal("120.00"), currency="USD",
            )

    def test_installments_rank_unique_and_ordered(self):
        from django.db import transaction

        scale = FeeScale.objects.create(
            fee_item=self.item, school_class=self.klass, school_year=self.year,
            amount=Decimal("100.00"), currency="USD",
        )
        Installment.objects.create(
            fee_scale=scale, rank=1, due_date=date(2026, 10, 1),
            amount=Decimal("50.00"),
        )
        Installment.objects.create(
            fee_scale=scale, rank=2, due_date=date(2027, 1, 1),
            amount=Decimal("50.00"),
        )
        with transaction.atomic():
            with self.assertRaises(IntegrityError):
                Installment.objects.create(
                    fee_scale=scale, rank=1, due_date=date(2026, 11, 1),
                    amount=Decimal("50.00"),
                )
        ranks = [i.rank for i in scale.installments.all()]
        self.assertEqual(ranks, [1, 2])
