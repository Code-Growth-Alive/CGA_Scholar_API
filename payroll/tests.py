from datetime import date
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.test import TestCase

from academic.models import Direction, Staff
from saas.models import School, User
from treasury.models import CashBox, Transaction

from .models import Payslip, SalaryAdvance, SalaryContract


class PayrollFixture(TestCase):
    def setUp(self):
        self.user = User.objects.create_user("dir", password="x", role=User.Role.DIRECTOR)
        self.school = School.objects.create(name="L'Amitié")
        self.direction = Direction.objects.create(
            school=self.school, code=Direction.Code.SECONDARY, name="Secondary"
        )
        self.staff = Staff.objects.create_user(
            "t1", password="x", school=self.school,
            employee_number="E1", staff_type=Staff.StaffType.TEACHER,
        )


class ContractTests(PayrollFixture):
    def test_only_one_active_contract_per_staff(self):
        c1 = SalaryContract.objects.create(
            school=self.school, created_by=self.user, staff=self.staff,
            base_amount=Decimal("500.00"), currency="USD",
            start_date=date(2026, 1, 1),
        )
        c2 = SalaryContract.objects.create(
            school=self.school, created_by=self.user, staff=self.staff,
            base_amount=Decimal("600.00"), currency="USD",
            start_date=date(2026, 9, 1),
        )
        c1.refresh_from_db()
        self.assertFalse(c1.is_active)
        self.assertTrue(c2.is_active)


class AdvanceTests(PayrollFixture):
    def _tx(self):
        box = CashBox.objects.create(
            school=self.school, created_by=self.user,
            code="S", label="Secondary box", direction=self.direction,
        )
        return Transaction.objects.create(
            school=self.school, created_by=self.user, cash_box=box,
            type=Transaction.Type.SALARY_ADVANCE,
            number=Transaction.allocate_number(box, Transaction.Type.SALARY_ADVANCE),
            amount=Decimal("100.00"), currency="USD",
        )

    def test_remaining_defaults_to_amount(self):
        adv = SalaryAdvance.objects.create(
            school=self.school, created_by=self.user, staff=self.staff,
            amount=Decimal("100.00"), currency="USD", date=date(2026, 10, 1),
            transaction=self._tx(),
        )
        self.assertEqual(adv.remaining, Decimal("100.00"))


class PayslipTests(PayrollFixture):
    def make_payslip(self, period="2026-10", gross="500", deductions="50",
                     recovered="0"):
        return Payslip.objects.create(
            school=self.school, created_by=self.user, staff=self.staff,
            period=period, gross=Decimal(gross), deductions=Decimal(deductions),
            advance_recovered=Decimal(recovered), currency="USD",
        )

    def test_net_computed_on_save(self):
        p = self.make_payslip()
        self.assertEqual(p.net, Decimal("450.00"))

    def test_net_never_negative(self):
        p = self.make_payslip(gross="100", deductions="50", recovered="200")
        self.assertEqual(p.net, Decimal("0.00"))

    def test_unique_staff_period(self):
        self.make_payslip()
        from django.db import IntegrityError
        with self.assertRaises(IntegrityError):
            self.make_payslip()

    def test_immutable_once_approved(self):
        p = self.make_payslip()
        p.status = Payslip.Status.APPROVED
        p.save()
        p.gross = Decimal("9999.00")
        with self.assertRaises(ValidationError) as ctx:
            p.save()
        self.assertIn("immuable", str(ctx.exception).lower())
