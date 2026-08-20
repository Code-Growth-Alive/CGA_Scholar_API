from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class FeeSchedule(models.Model):
    """Tarif de frais scolaire configuré par année scolaire."""

    school_year = models.ForeignKey(
        "schools.SchoolYear",
        on_delete=models.CASCADE,
        related_name="fee_schedules",
        verbose_name="année scolaire",
    )
    school_class = models.ForeignKey(
        "schools.SchoolClass",
        on_delete=models.CASCADE,
        related_name="fee_schedules",
        verbose_name="classe",
    )
    term = models.CharField(
        "trimestre",
        max_length=20,
        choices=[
            ("T1", "Trimestre 1"),
            ("T2", "Trimestre 2"),
            ("T3", "Trimestre 3"),
        ],
    )
    amount = models.DecimalField("montant", max_digits=10, decimal_places=2)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "tarif scolaire"
        verbose_name_plural = "tarifs scolaires"
        unique_together = ["school_year", "school_class", "term"]

    def __str__(self):
        return f"{self.school_class} — {self.term}: {self.amount} FC"


class CashRegister(models.Model):
    """Caisse physique de l'école (primaire ou secondaire)."""

    name = models.CharField("nom", max_length=100)
    school = models.ForeignKey(
        "schools.School",
        on_delete=models.CASCADE,
        related_name="cash_registers",
        verbose_name="école",
    )
    cashier = models.OneToOneField(
        "users.User",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="cash_register",
        verbose_name="caissier",
    )
    school_type = models.CharField(
        "type",
        max_length=20,
        choices=[("primaire", "Primaire"), ("secondaire", "Secondaire")],
    )
    is_active = models.BooleanField("actif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "caisse"
        verbose_name_plural = "caisses"
        unique_together = ["school", "school_type"]

    def __str__(self):
        return f"{self.name} ({self.school.name})"

    @property
    def balance(self):
        """Calcule le solde actuel = total entrées - total sorties."""
        from django.db.models import Sum

        entries = self.entries.aggregate(total=Sum("amount"))["total"] or 0
        payments = self.payments.aggregate(total=Sum("amount"))["total"] or 0
        expenses = self.expenses.aggregate(total=Sum("amount"))["total"] or 0
        return entries + payments - expenses


class CashRegisterBalance(models.Model):
    """Relevé de caisse journalier (ouverture / fermeture)."""

    cash_register = models.ForeignKey(
        CashRegister,
        on_delete=models.CASCADE,
        related_name="balances",
        verbose_name="caisse",
    )
    balance_date = models.DateField("date")
    opening = models.DecimalField(
        "ouverture", max_digits=15, decimal_places=2, default=0
    )
    closing = models.DecimalField(
        "fermeture", max_digits=15, decimal_places=2, null=True, blank=True
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "relevé de caisse"
        verbose_name_plural = "relevés de caisse"
        unique_together = ["cash_register", "balance_date"]
        ordering = ["-balance_date"]

    def __str__(self):
        return f"{self.cash_register} — {self.balance_date}"

    @property
    def computed_closing(self):
        """Solde de fermeture calculé = opening + entrées - sorties du jour."""
        from django.db.models import Sum

        day_entries = OtherEntry.objects.filter(
            cash_register=self.cash_register,
            entry_date=self.balance_date,
        ).aggregate(total=Sum("amount"))["total"] or 0

        day_payments = StudentPayment.objects.filter(
            cash_register=self.cash_register,
            payment_date=self.balance_date,
        ).aggregate(total=Sum("amount"))["total"] or 0

        day_expenses = Expense.objects.filter(
            cash_register=self.cash_register,
            expense_date=self.balance_date,
        ).aggregate(total=Sum("amount"))["total"] or 0

        return self.opening + day_entries + day_payments - day_expenses


class Student(models.Model):
    """Élève inscrit dans l'école."""

    matricule = models.CharField("matricule", max_length=50, unique=True, blank=True)
    first_name = models.CharField("prénom", max_length=150)
    last_name = models.CharField("nom", max_length=150)
    date_of_birth = models.DateField("date de naissance", null=True, blank=True)
    gender = models.CharField(
        "sexe",
        max_length=1,
        choices=[("M", "Masculin"), ("F", "Féminin")],
    )
    parent_name = models.CharField("nom du parent/tuteur", max_length=255)
    parent_phone = models.CharField("téléphone parent", max_length=20)
    school = models.ForeignKey(
        "schools.School",
        on_delete=models.CASCADE,
        related_name="students",
        verbose_name="école",
    )
    photo = models.ImageField("photo", upload_to="students/", blank=True)
    is_active = models.BooleanField("actif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "élève"
        verbose_name_plural = "élèves"
        ordering = ["last_name", "first_name"]

    def __str__(self):
        return f"{self.first_name} {self.last_name} ({self.matricule})"

    def save(self, *args, **kwargs):
        if not self.matricule:
            self.matricule = self._generate_matricule()
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_matricule():
        year = timezone.now().year
        last = Student.objects.filter(
            matricule__startswith=f"ELV-{year}"
        ).order_by("-matricule").first()
        if last:
            last_num = int(last.matricule.split("-")[-1])
            new_num = last_num + 1
        else:
            new_num = 1
        return f"ELV-{year}-{new_num:04d}"


class StudentClass(models.Model):
    """Affectation d'un élève à une classe pour une année scolaire."""

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="enrollments",
        verbose_name="élève",
    )
    school_class = models.ForeignKey(
        "schools.SchoolClass",
        on_delete=models.CASCADE,
        related_name="students",
        verbose_name="classe",
    )
    school_year = models.ForeignKey(
        "schools.SchoolYear",
        on_delete=models.CASCADE,
        related_name="student_enrollments",
        verbose_name="année scolaire",
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "inscription"
        verbose_name_plural = "inscriptions"
        unique_together = ["student", "school_year"]

    def __str__(self):
        return f"{self.student} → {self.school_class}"


class StudentPayment(models.Model):
    """Paiement de frais scolaire par un élève."""

    receipt_number = models.CharField("numéro de reçu", max_length=50, unique=True)
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name="élève",
    )
    school_class = models.ForeignKey(
        "schools.SchoolClass",
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name="classe",
    )
    amount = models.DecimalField("montant", max_digits=10, decimal_places=2)
    payment_date = models.DateField("date de paiement", default=timezone.now)
    payment_method = models.CharField(
        "mode de paiement",
        max_length=20,
        choices=[
            ("cash", "Espèces"),
            ("mobile_money", "Mobile Money"),
            ("bank", "Virement Bancaire"),
        ],
        default="cash",
    )
    motif = models.CharField("motif", max_length=255)
    cash_register = models.ForeignKey(
        CashRegister,
        on_delete=models.CASCADE,
        related_name="payments",
        verbose_name="caisse",
    )
    recorded_by = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="recorded_payments",
        verbose_name="enregistré par",
    )
    notes = models.TextField("observations", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "paiement"
        verbose_name_plural = "paiements"
        ordering = ["-payment_date"]

    def __str__(self):
        return f"{self.receipt_number} — {self.student} — {self.amount}"

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Le montant doit être supérieur à zéro.")

    @property
    def total_paid(self):
        """Total payé par cet élève pour l'année scolaire courante."""
        from django.db.models import Sum
        from schools.models import SchoolYear
        year = SchoolYear.objects.filter(
            school=self.cash_register.school, is_active=True
        ).first()
        if not year:
            return 0
        enrollments = StudentClass.objects.filter(
            student=self.student, school_year=year
        )
        return (
            StudentPayment.objects.filter(
                student=self.student,
                school_class__in=enrollments.values("school_class"),
            ).aggregate(total=Sum("amount"))["total"]
            or 0
        )

    @property
    def total_due(self):
        """Total dû par cet élève (somme des tarifs de ses classes)."""
        from django.db.models import Sum
        from schools.models import SchoolYear
        year = SchoolYear.objects.filter(
            school=self.cash_register.school, is_active=True
        ).first()
        if not year:
            return 0
        enrollments = StudentClass.objects.filter(
            student=self.student, school_year=year
        )
        total = 0
        for enrollment in enrollments:
            fees = FeeSchedule.objects.filter(
                school_year=year,
                school_class=enrollment.school_class,
            ).aggregate(total=Sum("amount"))["total"] or 0
            total += fees
        return total

    @property
    def remaining(self):
        """Reste à payer."""
        return max(0, self.total_due - self.total_paid)

    @property
    def solvency_status(self):
        """Statut de solvabilité: paid / partial / unpaid."""
        if self.total_due == 0:
            return "unpaid"
        paid = self.total_paid
        if paid >= self.total_due:
            return "paid"
        elif paid > 0:
            return "partial"
        return "unpaid"


class OtherEntry(models.Model):
    """Autres entrées de fonds (subventions, entreprises, partenaires)."""

    receipt_number = models.CharField("numéro de bon", max_length=50, unique=True)
    amount = models.DecimalField("montant", max_digits=15, decimal_places=2)
    entry_date = models.DateField("date", default=timezone.now)
    source_name = models.CharField("source / tiers", max_length=255)
    source_type = models.CharField(
        "type de source",
        max_length=20,
        choices=[
            ("entreprise", "Entreprise"),
            ("subvention", "Subvention"),
            ("partenaire", "Partenaire"),
            ("autre", "Autre"),
        ],
    )
    motif = models.CharField("motif", max_length=255)
    cash_register = models.ForeignKey(
        CashRegister,
        on_delete=models.CASCADE,
        related_name="entries",
        verbose_name="caisse",
    )
    recorded_by = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="recorded_entries",
        verbose_name="enregistré par",
    )
    notes = models.TextField("observations", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "autre entrée"
        verbose_name_plural = "autres entrées"
        ordering = ["-entry_date"]

    def __str__(self):
        return f"{self.receipt_number} — {self.source_name} — {self.amount}"

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Le montant doit être supérieur à zéro.")


class Expense(models.Model):
    """Sortie de fonds (dépenses opérationnelles)."""

    receipt_number = models.CharField("numéro de bon", max_length=50, unique=True)
    amount = models.DecimalField("montant", max_digits=15, decimal_places=2)
    expense_date = models.DateField("date", default=timezone.now)
    beneficiary = models.CharField("bénéficiaire", max_length=255)
    category = models.CharField(
        "catégorie",
        max_length=50,
        choices=[
            ("fournitures", "Fournitures"),
            ("maintenance", "Maintenance"),
            ("salaire", "Salaires"),
            ("charge", "Charges"),
            ("autre", "Autre"),
        ],
    )
    motif = models.CharField("motif", max_length=255)
    cash_register = models.ForeignKey(
        CashRegister,
        on_delete=models.CASCADE,
        related_name="expenses",
        verbose_name="caisse",
    )
    recorded_by = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="recorded_expenses",
        verbose_name="enregistré par",
    )
    notes = models.TextField("observations", blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "dépense"
        verbose_name_plural = "dépenses"
        ordering = ["-expense_date"]

    def __str__(self):
        return f"{self.receipt_number} — {self.beneficiary} — {self.amount}"

    def clean(self):
        if self.amount <= 0:
            raise ValidationError("Le montant doit être supérieur à zéro.")
