from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import CURRENCY_CHOICES


class FeeItem(SchoolScopedModel):
    """Tuition, registration, operating fees..."""

    label = models.CharField(max_length=100)
    direction = models.ForeignKey(
        "academic.Direction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="fee_items",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name_plural = "fee items"

    def __str__(self):
        return self.label


class FeeScale(models.Model):
    """Amount of a fee item for a class and school year, in a currency."""

    fee_item = models.ForeignKey(FeeItem, on_delete=models.CASCADE, related_name="scales")
    school_class = models.ForeignKey(
        "academic.Class", on_delete=models.CASCADE, related_name="fee_scales"
    )
    school_year = models.ForeignKey(
        "saas.SchoolYear", on_delete=models.CASCADE, related_name="fee_scales"
    )
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)

    class Meta:
        unique_together = ["fee_item", "school_class", "school_year"]

    def __str__(self):
        return f"{self.fee_item} — {self.school_class}: {self.amount} {self.currency}"

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("amount must be positive.")


class Installment(models.Model):
    """Due date and partial amount of a fee scale."""

    fee_scale = models.ForeignKey(FeeScale, on_delete=models.CASCADE, related_name="installments")
    rank = models.PositiveIntegerField()
    due_date = models.DateField()
    amount = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        unique_together = ["fee_scale", "rank"]
        ordering = ["rank"]

    def __str__(self):
        return f"{self.fee_scale} #{self.rank} — {self.due_date}"


class StudentDebt(TimeStampedModel):
    """Student's debt generated from a fee scale. Idempotent per (student, item, year)."""

    student = models.ForeignKey(
        "academic.Student", on_delete=models.CASCADE, related_name="debts"
    )
    fee_item = models.ForeignKey(FeeItem, on_delete=models.PROTECT, related_name="debts")
    school_year = models.ForeignKey(
        "saas.SchoolYear", on_delete=models.PROTECT, related_name="debts"
    )
    amount_due = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    discount_amount = models.DecimalField(max_digits=14, decimal_places=2, default=0)
    discount_reason = models.CharField(max_length=255, null=True, blank=True)
    discount_approved_by = models.ForeignKey(
        "saas.User", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="approved_discounts",
    )

    class Meta:
        unique_together = ["student", "fee_item", "school_year"]
        verbose_name_plural = "student debts"

    def __str__(self):
        return f"{self.student} — {self.fee_item}: {self.amount_due} {self.currency}"

    @property
    def net_due(self):
        return self.amount_due - self.discount_amount

    @property
    def amount_paid(self):
        from treasury.models import Transaction

        return (
            Transaction.objects.filter(
                student_id=self.student_id,
                fee_item_id=self.fee_item_id,
                school_id=self.student.school_id,
                type=Transaction.Type.STUDENT_PAYMENT,
                status=Transaction.Status.POSTED,
                currency=self.currency,
                date__lte=self.school_year.end_date,
                date__gte=self.school_year.start_date,
            ).aggregate(total=models.Sum("amount"))["total"]
            or Decimal("0.00")
        )

    @property
    def remaining(self):
        return self.net_due - self.amount_paid

    @property
    def solvency_status(self):
        """PAID / PARTIAL / UNPAID (OVERDUE is flagged at installment level)."""
        if self.remaining <= 0:
            return "PAID"
        if self.amount_paid > 0:
            return "PARTIAL"
        return "UNPAID"

    @property
    def is_overdue(self):
        from django.utils import timezone

        overdue_installments = Installment.objects.filter(
            fee_scale__fee_item_id=self.fee_item_id,
            fee_scale__school_year_id=self.school_year_id,
            due_date__lt=timezone.now().date(),
        )
        for inst in overdue_installments:
            allocated = min(inst.amount, max(self.remaining, 0))
            if allocated > 0:
                return True
        return False
