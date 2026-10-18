from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import CURRENCY_CHOICES, User


class SalaryContract(SchoolScopedModel):
    """Active salary contract of a staff member. One active per staff."""

    staff = models.ForeignKey(
        "academic.Staff", on_delete=models.CASCADE, related_name="salary_contracts"
    )
    base_amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ["staff", "start_date"]

    def __str__(self):
        return f"{self.staff}: {self.base_amount} {self.currency}"

    def save(self, *args, **kwargs):
        if self.is_active:
            SalaryContract.objects.filter(
                staff_id=self.staff_id, is_active=True
            ).exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)


class SalaryAdvance(SchoolScopedModel):
    """Cash advance to a staff member, recovered from future payslips."""

    class RecoveryPlan(models.TextChoices):
        FULL_NEXT_PAYSLIP = "FULL_NEXT_PAYSLIP", "Full from next payslip"
        INSTALLMENTS = "INSTALLMENTS", "Installments"

    staff = models.ForeignKey(
        "academic.Staff", on_delete=models.CASCADE, related_name="salary_advances"
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    date = models.DateField()
    transaction = models.ForeignKey(
        "treasury.Transaction", on_delete=models.PROTECT, related_name="salary_advances"
    )
    recovery_plan = models.CharField(
        max_length=20, choices=RecoveryPlan.choices, default=RecoveryPlan.FULL_NEXT_PAYSLIP
    )
    remaining = models.DecimalField(max_digits=14, decimal_places=2)

    def __str__(self):
        return f"Advance {self.staff} — {self.amount} {self.currency}"

    def save(self, *args, **kwargs):
        if self.amount <= 0:
            raise ValidationError("amount must be positive.")
        if self.remaining is None:
            self.remaining = self.amount
        super().save(*args, **kwargs)


class Payslip(SchoolScopedModel):
    """Monthly payslip. Immutable once APPROVED."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Draft"
        APPROVED = "APPROVED", "Approved"
        PAID = "PAID", "Paid"

    staff = models.ForeignKey(
        "academic.Staff", on_delete=models.CASCADE, related_name="payslips"
    )
    period = models.CharField(max_length=7)  # YYYY-MM
    gross = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    deductions = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    advance_recovered = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    net = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.DRAFT
    )
    number = models.CharField(max_length=30, null=True, blank=True)
    transaction = models.ForeignKey(
        "treasury.Transaction", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="payslips",
    )

    class Meta:
        unique_together = ["staff", "period"]
        ordering = ["-period"]

    # Fields frozen once the payslip is APPROVED/PAID (status, transaction
    # and number may still change through the approve/pay workflows).
    IMMUTABLE_FIELDS = (
        "school", "staff", "period", "gross", "deductions",
        "advance_recovered", "currency",
    )

    def __str__(self):
        return f"Payslip {self.staff} — {self.period}"

    @property
    def is_locked(self):
        return self.status in (self.Status.APPROVED, self.Status.PAID)

    def compute_net(self):
        """net = gross − deductions − advance_recovered, never negative."""
        self.net = max(
            Decimal("0.00"), self.gross - self.deductions - self.advance_recovered
        )
        return self.net

    def save(self, *args, **kwargs):
        if self.pk:
            original = Payslip.objects.get(pk=self.pk)
            if original.is_locked:
                changed = [
                    f
                    for f in self.IMMUTABLE_FIELDS
                    if getattr(original, f) != getattr(self, f)
                ]
                if changed:
                    raise ValidationError(
                        "Approved payslips are immutable; use a reversal."
                    )
        self.compute_net()
        super().save(*args, **kwargs)


class PayslipLine(models.Model):
    """Allowance, bonus or deduction line composing a payslip."""

    class LineType(models.TextChoices):
        EARNING = "EARNING", "Earning"
        DEDUCTION = "DEDUCTION", "Deduction"

    payslip = models.ForeignKey(Payslip, on_delete=models.CASCADE, related_name="lines")
    label = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=LineType.choices)
    amount = models.DecimalField(max_digits=14, decimal_places=2)

    def __str__(self):
        return f"{self.label}: {self.amount}"

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("amount must be positive.")
