from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import CURRENCY_CHOICES


class FeeItem(SchoolScopedModel):
    """Frais de scolarité, d'inscription, frais de fonctionnement, location de salle...

    Portée : toute l'école (``direction`` vide), une direction, et/ou une
    liste de classes précises (``classes``). Une classe hors portée ne peut
    pas recevoir de barème pour cette rubrique.
    """

    label = models.CharField(max_length=100)
    direction = models.ForeignKey(
        "academic.Direction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="fee_items",
    )
    classes = models.ManyToManyField(
        "academic.Class",
        blank=True,
        related_name="restricted_fee_items",
        help_text="Vide = toutes les classes de la direction (ou de l'école).",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "rubrique de frais"
        verbose_name_plural = "rubriques de frais"

    def __str__(self):
        return self.label

    def applicable_classes(self):
        from academic.models import Class

        queryset = Class.objects.filter(direction__school_id=self.school_id)
        if self.direction_id:
            queryset = queryset.filter(direction_id=self.direction_id)
        if self.pk and self.classes.exists():
            queryset = queryset.filter(pk__in=self.classes.values("pk"))
        return queryset

    def applies_to(self, school_class):
        if school_class is None:
            return False
        if school_class.direction.school_id != self.school_id:
            return False
        if self.direction_id and school_class.direction_id != self.direction_id:
            return False
        if self.pk and self.classes.exists():
            return self.classes.filter(pk=school_class.pk).exists()
        return True


class FeeScale(models.Model):
    """Montant d'une rubrique de frais pour une classe et une année scolaire, dans une devise."""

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
        verbose_name = "barème de frais"
        verbose_name_plural = "barèmes de frais"
        unique_together = ["fee_item", "school_class", "school_year"]

    def __str__(self):
        return f"{self.fee_item} — {self.school_class}: {self.amount} {self.currency}"

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("le montant doit être positif.")


class Installment(models.Model):
    """Date d'échéance et montant partiel d'un barème de frais."""

    fee_scale = models.ForeignKey(FeeScale, on_delete=models.CASCADE, related_name="installments")
    rank = models.PositiveIntegerField()
    due_date = models.DateField()
    amount = models.DecimalField(max_digits=14, decimal_places=2)

    class Meta:
        verbose_name = "échéance"
        verbose_name_plural = "échéances"
        unique_together = ["fee_scale", "rank"]
        ordering = ["rank"]

    def __str__(self):
        return f"{self.fee_scale} #{self.rank} — {self.due_date}"


class StudentDebt(TimeStampedModel):
    """Dette de l'élève générée à partir d'un barème de frais. Idempotente par (élève, rubrique, année)."""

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
        verbose_name = "dette de l'élève"
        verbose_name_plural = "dettes de l'élève"
        unique_together = ["student", "fee_item", "school_year"]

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
                applied_currency=self.currency,
                date__lte=self.school_year.end_date,
                date__gte=self.school_year.start_date,
            ).aggregate(total=models.Sum("applied_amount"))["total"]
            or Decimal("0.00")
        )

    @property
    def remaining(self):
        return self.net_due - self.amount_paid

    @property
    def solvency_status(self):
        """PAID / PARTIAL / UNPAID (OVERDUE est signalé au niveau de l'échéance)."""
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
            due_date__lt=timezone.localdate(),
        )
        for inst in overdue_installments:
            allocated = min(inst.amount, max(self.remaining, 0))
            if allocated > 0:
                return True
        return False
