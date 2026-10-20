from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import CURRENCY_CHOICES, User


class SalaryContract(SchoolScopedModel):
    """Contrat de salaire actif d'un membre du personnel. Un seul actif par personnel."""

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
    """Avance sur salaire à un membre du personnel, récupérée sur les fiches de paie futures."""

    class RecoveryPlan(models.TextChoices):
        FULL_NEXT_PAYSLIP = "FULL_NEXT_PAYSLIP", "Total sur la prochaine fiche de paie"
        INSTALLMENTS = "INSTALLMENTS", "Échelonné"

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
        return f"Avance {self.staff} — {self.amount} {self.currency}"

    def save(self, *args, **kwargs):
        if self.amount <= 0:
            raise ValidationError("Le montant doit être positif.")
        if self.remaining is None:
            self.remaining = self.amount
        super().save(*args, **kwargs)


class Payslip(SchoolScopedModel):
    """Fiche de paie mensuelle. Immuable une fois approuvée."""

    class Status(models.TextChoices):
        DRAFT = "DRAFT", "Brouillon"
        APPROVED = "APPROVED", "Approuvé"
        PAID = "PAID", "Payé"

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
        return f"Fiche de paie {self.staff} — {self.period}"

    @property
    def is_locked(self):
        return self.status in (self.Status.APPROVED, self.Status.PAID)

    def compute_net(self):
        """net = brut − retenues − avance récupérée, jamais négatif."""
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
                        "Les fiches de paie approuvées sont immuables ; utilisez une annulation."
                    )
        self.compute_net()
        super().save(*args, **kwargs)


class PayslipLine(models.Model):
    """Ligne de fiche de paie (indemnité, prime ou retenue) composant une fiche de paie."""

    class LineType(models.TextChoices):
        EARNING = "EARNING", "Gain"
        DEDUCTION = "DEDUCTION", "Retenue"

    payslip = models.ForeignKey(Payslip, on_delete=models.CASCADE, related_name="lines")
    label = models.CharField(max_length=100)
    type = models.CharField(max_length=10, choices=LineType.choices)
    amount = models.DecimalField(max_digits=14, decimal_places=2)

    def __str__(self):
        return f"{self.label}: {self.amount}"

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Le montant doit être positif.")


PAYSLIP_STATUS_CHOICES = Payslip.Status
