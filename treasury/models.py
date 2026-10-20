from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import SchoolScopedModel, SequenceCounter, TimeStampedModel
from saas.models import CURRENCY_CHOICES, User


class CashBox(SchoolScopedModel):
    """Caisse physique. Exactement 2 pour l'école pilote (primaire/secondaire)."""

    code = models.CharField(max_length=10)
    label = models.CharField(max_length=100)
    direction = models.ForeignKey(
        "academic.Direction", on_delete=models.CASCADE, related_name="cash_boxes"
    )
    cashier = models.OneToOneField(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="cash_box"
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        unique_together = ["school", "code"]
        verbose_name = "caisse"
        verbose_name_plural = "caisses"

    def __str__(self):
        return f"{self.label} ({self.code})"

    def balance(self, currency):
        """Solde disponible dans une devise : encaissements comptabilisés − dépenses comptabilisées."""
        txs = self.transactions.filter(status=Transaction.Status.POSTED, currency=currency)
        total = txs.aggregate(
            total=models.Sum(
                models.Case(
                    models.When(
                        type__in=Transaction.INFLOW_TYPES, then=models.F("amount")
                    ),
                    default=-models.F("amount"),
                    output_field=models.DecimalField(),
                )
            )
        )["total"]
        return (total or Decimal("0.00")).quantize(Decimal("0.00"))


    @property
    def balance_usd(self):
        return self.balance("USD")

    @property
    def balance_cdf(self):
        return self.balance("CDF")


class ExpenseCategory(SchoolScopedModel):
    label = models.CharField(max_length=100)
    direction = models.ForeignKey(
        "academic.Direction",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="expense_categories",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "catégorie de dépense"
        verbose_name_plural = "catégories de dépense"

    def __str__(self):
        return self.label


class ExchangeRate(SchoolScopedModel):
    date = models.DateField()
    source_currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    target_currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    rate = models.DecimalField(max_digits=14, decimal_places=6)
    set_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="exchange_rates_set"
    )

    class Meta:
        unique_together = ["school", "date", "source_currency", "target_currency"]
        verbose_name = "taux de change"
        verbose_name_plural = "taux de change"

    def __str__(self):
        return f"{self.source_currency}→{self.target_currency} @ {self.date}: {self.rate}"


class Transaction(SchoolScopedModel):
    """Opération financière à écriture unique sur une caisse."""

    class Type(models.TextChoices):
        STUDENT_PAYMENT = "STUDENT_PAYMENT", "Paiement de l'élève"
        OTHER_INCOME = "OTHER_INCOME", "Autres recettes"
        EXPENSE = "EXPENSE", "Dépense"
        BANK_DEPOSIT = "BANK_DEPOSIT", "Dépôt bancaire"
        SALARY_PAYMENT = "SALARY_PAYMENT", "Paiement de salaire"
        SALARY_ADVANCE = "SALARY_ADVANCE", "Avance sur salaire"

    class Status(models.TextChoices):
        PENDING_APPROVAL = "PENDING_APPROVAL", "En attente d'approbation"
        POSTED = "POSTED", "Comptabilisé"
        REVERSED = "REVERSED", "Extourné"
        REJECTED = "REJECTED", "Rejeté"

    class Method(models.TextChoices):
        CASH = "CASH", "Espèces"
        BANK = "BANK", "Banque"
        MOBILE_MONEY = "MOBILE_MONEY", "Mobile money"

    INFLOW_TYPES = (Type.STUDENT_PAYMENT, Type.OTHER_INCOME)

    cash_box = models.ForeignKey(
        CashBox, on_delete=models.PROTECT, related_name="transactions"
    )
    type = models.CharField(max_length=20, choices=Type.choices)
    number = models.CharField(max_length=30)
    date = models.DateField(default=timezone.localdate)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    exchange_rate = models.ForeignKey(
        ExchangeRate, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="transactions",
    )
    method = models.CharField(
        max_length=15, choices=Method.choices, default=Method.CASH
    )
    reference = models.CharField(max_length=100, null=True, blank=True)
    reason = models.CharField(max_length=255, null=True, blank=True)
    counterparty = models.CharField(max_length=255, null=True, blank=True)
    student = models.ForeignKey(
        "academic.Student", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="transactions",
    )
    fee_item = models.ForeignKey(
        "fees.FeeItem", on_delete=models.SET_NULL, null=True, blank=True,
        related_name="transactions",
    )
    category = models.ForeignKey(
        ExpenseCategory, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="transactions",
    )
    payroll_ref = models.CharField(max_length=50, null=True, blank=True)
    status = models.CharField(
        max_length=20, choices=Status.choices, default=Status.POSTED
    )
    reversal_of = models.ForeignKey(
        "self", on_delete=models.PROTECT, null=True, blank=True, related_name="reversals"
    )
    idempotency_key = models.CharField(max_length=100, null=True, blank=True)
    approved_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True, related_name="approved_transactions"
    )
    posted_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ["cash_box", "number"]
        indexes = [
            models.Index(fields=["school", "date"]),
            models.Index(fields=["school", "idempotency_key"]),
        ]
        ordering = ["-date", "-id"]
        verbose_name = "transaction"
        verbose_name_plural = "transactions"

    PREFIXES = {
        Type.STUDENT_PAYMENT: "REC",
        Type.OTHER_INCOME: "BIN",
        Type.EXPENSE: "BOUT",
        Type.BANK_DEPOSIT: "BDP",
        Type.SALARY_PAYMENT: "PAY",
        Type.SALARY_ADVANCE: "ADV",
    }

    def __str__(self):
        return f"{self.number} — {self.get_type_display()} {self.amount} {self.currency}"

    @property
    def is_outflow(self):
        return self.type not in self.INFLOW_TYPES

    @property
    def signed_amount(self):
        return -self.amount if self.is_outflow else self.amount

    @classmethod
    def allocate_number(cls, cash_box, tx_type, date=None):
        """Style REC-P-2026-000123 : préfixe, lettre de direction, année, séquence."""
        date = date or timezone.localdate()
        section_letter = cash_box.direction.code[0]
        scope = f"{cls.PREFIXES[tx_type]}-{section_letter}"
        return SequenceCounter.next_value(scope=scope, year=date.year)

    def _check_direction_scope(self):
        """Les opérations de caisse sont limitées à la direction, pas uniquement à l'école.

        Un paiement d'élève ne peut être comptabilisé que sur une caisse
        de la direction actuelle de l'élève ; une catégorie de dépense avec
        une direction doit correspondre à la direction de la caisse.
        """
        if not self.cash_box_id:
            return
        box_direction_id = self.cash_box.direction_id

        if self.type == self.Type.STUDENT_PAYMENT and self.student_id:
            from academic.models import StudentClassHistory

            enrollment = (
                StudentClassHistory.objects.filter(student_id=self.student_id)
                .select_related("school_class__direction")
                .order_by("-start_date")
                .first()
            )
            if (
                enrollment
                and enrollment.school_class.direction_id != box_direction_id
            ):
                raise ValidationError(
                    "Incompatibilité de direction : cet élève appartient à une autre direction que celle de la caisse."
                )

        if (
            self.type == self.Type.EXPENSE
            and self.category_id
            and self.category.direction_id
            and self.category.direction_id != box_direction_id
        ):
            raise ValidationError(
                "Incompatibilité de direction : cette catégorie de dépense appartient à une autre direction que celle de la caisse."
            )

    def save(self, *args, **kwargs):
        if self.pk:
            original = Transaction.objects.get(pk=self.pk)
            if original.status == self.Status.POSTED:
                raise ValidationError("Les transactions comptabilisées sont immuables ; veuillez les extourner à la place.")
        if self.method in (self.Method.BANK, self.Method.MOBILE_MONEY) and not self.reference:
            raise ValidationError("La référence est obligatoire pour les paiements par banque ou mobile money.")
        if self.reversal_of and not self.reason:
            raise ValidationError("Un extourne nécessite un motif.")
        self._check_direction_scope()
        super().save(*args, **kwargs)

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Le montant doit être positif.")


class Attachment(TimeStampedModel):
    transaction = models.ForeignKey(
        Transaction, on_delete=models.CASCADE, related_name="attachments"
    )
    file = models.FileField(upload_to="transaction_attachments/")

    class Meta:
        verbose_name = "pièce jointe"
        verbose_name_plural = "pièces jointes"

    def __str__(self):
        return self.file.name


class CashClosure(SchoolScopedModel):
    """Inventaire physique quotidien vs solde théorique, par devise."""

    cash_box = models.ForeignKey(
        CashBox, on_delete=models.CASCADE, related_name="closures"
    )
    date = models.DateField()
    currency = models.CharField(max_length=3, choices=CURRENCY_CHOICES)
    theoretical_balance = models.DecimalField(max_digits=14, decimal_places=2)
    counted_balance = models.DecimalField(max_digits=14, decimal_places=2)
    gap = models.DecimalField(max_digits=14, decimal_places=2, default=0)

    class Meta:
        unique_together = ["cash_box", "date", "currency"]
        ordering = ["-date"]
        verbose_name = "clôture de caisse"
        verbose_name_plural = "clôtures de caisse"

    def __str__(self):
        return f"Clôture {self.cash_box} — {self.date} ({self.currency})"

    def save(self, *args, **kwargs):
        self.gap = self.counted_balance - self.theoretical_balance
        super().save(*args, **kwargs)


TRANSACTION_STATUS_CHOICES = Transaction.Status
