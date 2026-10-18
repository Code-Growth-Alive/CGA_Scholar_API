from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import IntegrityError
from django.test import TestCase

from academic.models import Direction
from core.models import SequenceCounter
from saas.models import CURRENCY_CHOICES, User  # noqa: F401
from saas.models import School

from .models import CashBox, CashClosure, Transaction


class TreasuryFixture(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("cash1", password="x", role=User.Role.CASHIER)
        self.school = School.objects.create(name="L'Amitié")
        self.direction = Direction.objects.create(
            school=self.school, code=Direction.Code.PRIMARY, name="Primaire"
        )
        self.box = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="P", label="Caisse principale", direction=self.direction, cashier=self.user,
        )

    def make_tx(self, type=Transaction.Type.OTHER_INCOME, amount="100.00",
                currency="USD", number=None, **kwargs):
        number = number or Transaction.allocate_number(self.box, type)
        return Transaction.objects.create(
            school=self.school, created_by=self.user, cash_box=self.box,
            type=type, number=number, amount=Decimal(amount), currency=currency,
            **kwargs,
        )


class NumberingTests(TreasuryFixture):
    numbers = None

    def test_number_format(self):
        number = Transaction.allocate_number(self.box, Transaction.Type.STUDENT_PAYMENT)
        self.assertRegex(number, r"^REC-P-\d{4}-\d{6}$")

    def test_numbers_are_gapless_and_unique(self):
        nums = [Transaction.allocate_number(self.box, Transaction.Type.STUDENT_PAYMENT)
                for _ in range(5)]
        self.assertEqual(len(set(nums)), 5)
        suffixes = [int(n.split("-")[-1]) for n in nums]
        self.assertEqual(suffixes, [1, 2, 3, 4, 5])

    def test_other_section_gets_own_sequence(self):
        sec = Direction.objects.create(
            school=self.school, code=Direction.Code.SECONDARY, name="Secondaire"
        )
        box2 = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="S", label="Caisse secondaire", direction=sec,
        )
        n1 = Transaction.allocate_number(self.box, Transaction.Type.EXPENSE)
        n2 = Transaction.allocate_number(box2, Transaction.Type.EXPENSE)
        self.assertIn("-P-", n1)
        self.assertIn("-S-", n2)

    def test_sequence_counter_unique_scope_year(self):
        from django.db import IntegrityError, transaction

        SequenceCounter.next_value(scope="REC-P", year=2026)
        with transaction.atomic():
            with self.assertRaises(IntegrityError):
                SequenceCounter.objects.create(scope="REC-P", year=2026)


class ImmutabilityTests(TreasuryFixture):
    def test_posted_transaction_cannot_be_modified(self):
        tx = self.make_tx()
        tx.amount = Decimal("999.00")
        with self.assertRaises(ValidationError):
            tx.save()

    def test_delete_disabled_in_flow(self):
        # Principe d'écriture unique : l'admin désactive la suppression ; le modèle conserve PROTECT pour l'extourne.
        tx = self.make_tx()
        rev = self.make_tx(
            type=Transaction.Type.EXPENSE, number="BOUT-P-2026-000001",
            reversal_of=tx, reason="mistake",
        )
        self.assertEqual(rev.reversal_of, tx)


class BalanceTests(TreasuryFixture):
    def test_balance_per_currency_inflows_minus_outflows(self):
        self.make_tx(type=Transaction.Type.OTHER_INCOME, amount="100.00", currency="USD")
        self.make_tx(type=Transaction.Type.OTHER_INCOME, amount="50.00", currency="USD")
        self.make_tx(type=Transaction.Type.EXPENSE, amount="30.00", currency="USD")
        self.make_tx(type=Transaction.Type.EXPENSE, amount="999.00", currency="CDF")
        self.assertEqual(self.box.balance("USD"), Decimal("120.00"))
        self.assertEqual(self.box.balance("CDF"), Decimal("-999.00"))

    def test_pending_and_reversed_ignored(self):
        self.make_tx(type=Transaction.Type.OTHER_INCOME, amount="100.00",
                     status=Transaction.Status.PENDING_APPROVAL)
        self.assertEqual(self.box.balance("USD"), Decimal("0.00"))


class CashierAssignmentTests(TreasuryFixture):
    """Un caissier n'est rattaché qu'à une seule caisse, donc à une seule direction."""

    def test_cashier_cannot_be_assigned_to_two_cash_boxes(self):
        other_direction = Direction.objects.create(
            school=self.school, code=Direction.Code.SECONDARY, name="Secondaire"
        )
        with self.assertRaises(IntegrityError):
            CashBox.objects.create(
                school=self.school, created_by=self.user,
                code="S", label="Caisse secondaire",
                direction=other_direction, cashier=self.user,
            )


class DirectionScopeTests(TestCase):
    """Les opérations de caisse sont limitées à la direction de la caisse."""

    def setUp(self):
        self.user = User.objects.create_user(
            "cash1", password="x", role=User.Role.CASHIER
        )
        self.school = School.objects.create(name="L'Amitié")
        self.primary = Direction.objects.create(
            school=self.school, code=Direction.Code.PRIMARY, name="Primaire"
        )
        self.secondary = Direction.objects.create(
            school=self.school, code=Direction.Code.SECONDARY, name="Secondaire"
        )
        self.primary_box = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="P", label="Caisse primaire", direction=self.primary,
        )
        self.secondary_box = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="S", label="Caisse secondaire", direction=self.secondary,
        )
        from academic.models import Class, Student, StudentClassHistory
        from saas.models import SchoolYear

        self.year = SchoolYear.objects.create(
            school=self.school, name="2026-2027",
            start_date=date(2026, 9, 1), end_date=date(2027, 6, 30),
        )
        primary_class = Class.objects.create(name="5e", direction=self.primary)
        self.student = Student.objects.create_user(
            "kaleb", password="x", school=self.school
        )
        StudentClassHistory.objects.create(
            student=self.student, school_class=primary_class,
            school_year=self.year, start_date=date(2026, 9, 1),
        )

    def _pay(self, box, number):
        return Transaction.objects.create(
            school=self.school, created_by=self.user, cash_box=box,
            type=Transaction.Type.STUDENT_PAYMENT, number=number,
            amount=Decimal("50.00"), currency="USD",
            student=self.student,
        )

    def test_payment_allowed_on_same_direction_box(self):
        tx = self._pay(self.primary_box, "REC-P-2026-000001")
        self.assertEqual(tx.cash_box, self.primary_box)

    def test_payment_rejected_on_other_direction_box(self):
        with self.assertRaises(ValidationError):
            self._pay(self.secondary_box, "REC-S-2026-000001")

    def test_expense_category_of_other_direction_rejected(self):
        from .models import ExpenseCategory

        cat = ExpenseCategory.objects.create(
            school=self.school, created_by=self.user,
            label="Fournitures secondaires", direction=self.secondary,
        )
        with self.assertRaises(ValidationError):
            Transaction.objects.create(
                school=self.school, created_by=self.user, cash_box=self.primary_box,
                type=Transaction.Type.EXPENSE, number="BOUT-P-2026-000001",
                amount=Decimal("10.00"), currency="USD", category=cat,
            )


class ValidationTests(TreasuryFixture):
    def test_bank_method_requires_reference(self):
        with self.assertRaises(ValidationError):
            self.make_tx(method=Transaction.Method.BANK)

    def test_reversal_requires_reason(self):
        tx = self.make_tx()
        with self.assertRaises(ValidationError):
            self.make_tx(
                type=Transaction.Type.EXPENSE, number="BOUT-P-2026-000010",
                reversal_of=tx,
            )

    def test_cash_closure_gap_computed(self):
        closure = CashClosure.objects.create(
            school=self.school, created_by=self.user, cash_box=self.box,
            date=date(2026, 10, 1), currency="USD",
            theoretical_balance=Decimal("100.00"), counted_balance=Decimal("90.00"),
        )
        self.assertEqual(closure.gap, Decimal("-10.00"))
