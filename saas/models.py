import re
import uuid
from decimal import Decimal

from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import Q
from django.db.models.functions import Lower

from core.models import SchoolScopedModel, TimeStampedModel

class Currency(models.TextChoices):
    USD = "USD", "Dollar américain"
    CDF = "CDF", "Franc congolais"


CURRENCY_CHOICES = Currency.choices


class PaperSize(models.TextChoices):
    A4 = "A4", "A4"
    A5 = "A5", "A5"
    THERMAL_58 = "THERMAL_58", "Thermique 58 mm"
    THERMAL_80 = "THERMAL_80", "Thermique 80 mm"
    CUSTOM = "CUSTOM", "Personnalisé"


# Dimensions (largeur, hauteur) en mm des formats standard ; hauteur None =
# rouleau continu (tickets thermiques).
PAPER_DIMENSIONS_MM = {
    PaperSize.A4: (Decimal("210"), Decimal("297")),
    PaperSize.A5: (Decimal("148"), Decimal("210")),
    PaperSize.THERMAL_58: (Decimal("58"), None),
    PaperSize.THERMAL_80: (Decimal("80"), None),
}

class Sex(models.TextChoices):
    MALE = "male", "Masculin"
    FEMALE = "female", "Féminin"


class BillingCycle(models.TextChoices):
    MONTHLY = "monthly", "Mensuel"
    QUARTERLY = "quarterly", "Trimestriel"
    YEARLY = "yearly", "Annuel"


BILLING_CYCLE_MONTHS = {
    BillingCycle.MONTHLY: 1,
    BillingCycle.QUARTERLY: 3,
    BillingCycle.YEARLY: 12,
}


def add_months(day, months):
    """Ajoute ``months`` mois à une date (jour ramené à la fin du mois si besoin)."""
    import calendar

    month_index = day.month - 1 + months
    year = day.year + month_index // 12
    month = month_index % 12 + 1
    return day.replace(year=year, month=month, day=min(day.day, calendar.monthrange(year, month)[1]))


class Plan(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    price = models.DecimalField(max_digits=12, decimal_places=2, default=0)
    currency = models.CharField(
        max_length=3, choices=CURRENCY_CHOICES, default=Currency.USD
    )
    billing_cycle = models.CharField(
        max_length=10, choices=BillingCycle.choices, default=BillingCycle.YEARLY
    )
    max_students = models.PositiveIntegerField(
        null=True, blank=True, help_text="Vide = illimité."
    )
    max_users = models.PositiveIntegerField(
        null=True, blank=True, help_text="Vide = illimité."
    )
    is_active = models.BooleanField(default=True)
    sort_order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["sort_order", "price", "name"]
        verbose_name = "forfait"
        verbose_name_plural = "forfaits"

    def clean(self):
        if self.price is not None and self.price < 0:
            raise ValidationError({"price": "Le prix ne peut pas être négatif."})

    def __str__(self):
        return self.name


class User(AbstractUser):
    email = models.EmailField("email address", max_length=254)

    class Role(models.TextChoices):
        """Rôles système. Des rôles personnalisés peuvent s'y ajouter (RoleDefinition)."""

        PROMOTER = "promoter", "Promoteur"
        DIRECTOR = "director", "Directeur"
        SUPERVISOR = "supervisor", "Proviseur"
        PREFECT = "prefect", "Préfet"
        CASHIER = "cashier", "Caissier / Percepteur"
        ACCOUNTANT = "accountant", "Comptable"
        CGA_ADMIN = "cga_admin", "Administrateur"

    role = models.CharField(
        max_length=30, null=True, blank=True,
        help_text="Code d'un rôle défini dans RoleDefinition.",
    )
    phone = models.CharField(max_length=20, null=True, blank=True)
    sexe = models.CharField(
        max_length=10,
        choices=Sex.choices,
        null=True,
        blank=True,
    )
    address = models.CharField(max_length=255, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    failed_attempts = models.PositiveIntegerField(default=0)
    locked_until = models.DateTimeField(null=True, blank=True)
    must_change_password = models.BooleanField(
        default=False,
        help_text="Vrai lorsque le compte utilise un mot de passe attribué par un administrateur.",
    )


    class Meta:
        verbose_name = "utilisateur"
        verbose_name_plural = "utilisateurs"
        constraints = [
            models.CheckConstraint(condition=~Q(email=""), name="user_email_not_blank"),
            models.UniqueConstraint(Lower("email"), name="unique_user_email_ci"),
        ]

    def __str__(self):
        return self.get_full_name() or self.username

    def save(self, *args, **kwargs):
        if self.email:
            self.email = self.email.strip().lower()
        else:
            base = re.sub(r"[^a-zA-Z0-9._+-]+", ".", self.username or "user").strip(".")
            self.email = f"{base or 'user'}-{uuid.uuid4().hex[:8]}@users.cgascholar.local"
        update_fields = kwargs.get("update_fields")
        if update_fields is not None:
            kwargs["update_fields"] = set(update_fields) | {"email"}
        super().save(*args, **kwargs)

    def get_role_display(self):
        from core.rbac import role_label

        return role_label(self.role)

    @property
    def is_locked(self):
        from django.utils import timezone

        return bool(
            self.locked_until and self.locked_until > timezone.now()
        )


class RoleDefinition(TimeStampedModel):
    """Type d'utilisateur et ses permissions, gérés depuis l'administration."""

    code = models.SlugField(max_length=30)
    school = models.ForeignKey(
        "School",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="role_definitions",
        help_text=(
            "Vide : définition globale. Renseigné : définition propre à "
            "l'établissement, qui remplace la globale de même code."
        ),
    )
    name = models.CharField(max_length=100)
    description = models.TextField(blank=True, default="")
    permissions = models.JSONField(default=list, blank=True)
    is_system = models.BooleanField(
        default=False, help_text="Rôle fourni par l'application (non supprimable)."
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        ordering = ["name"]
        verbose_name = "type d'utilisateur"
        verbose_name_plural = "types d'utilisateurs"
        constraints = [
            models.UniqueConstraint(
                fields=["school", "code"], name="uniq_role_code_per_school"
            ),
            models.UniqueConstraint(
                fields=["code"],
                condition=models.Q(school__isnull=True),
                name="uniq_global_role_code",
            ),
        ]

    def __str__(self):
        return f"{self.name} ({self.school})" if self.school_id else self.name

    def clean(self):
        from core.rbac import PERMISSIONS

        unknown = sorted(set(self.permissions or []) - set(PERMISSIONS))
        if unknown:
            raise ValidationError(
                {"permissions": f"Permissions inconnues : {', '.join(unknown)}."}
            )


class UserSchoolMembership(models.Model):
    """Établissement et périmètre opérationnel d'un compte utilisateur."""

    user = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="school_memberships"
    )
    school = models.ForeignKey(
        "School", on_delete=models.CASCADE, related_name="user_memberships"
    )
    direction = models.ForeignKey(
        "academic.Direction", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="user_memberships",
    )
    cash_box = models.ForeignKey(
        "treasury.CashBox", on_delete=models.SET_NULL,
        null=True, blank=True, related_name="user_memberships",
    )
    role = models.CharField(max_length=30, null=True, blank=True)
    is_primary = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["user", "school"], name="unique_user_school_membership"
            ),
            models.UniqueConstraint(
                fields=["user"],
                condition=Q(is_primary=True, is_active=True),
                name="one_primary_active_membership_per_user",
            ),
        ]

    def get_role_display(self):
        from core.rbac import role_label

        return role_label(self.role)


# Le propriétaire d'un établissement est son promoteur. Le rôle « directeur »
# reste accepté pour les établissements configurés avant cette règle.
OWNER_ROLES = ("promoter", "director")


class School(TimeStampedModel):
    name = models.CharField(max_length=100)
    legal_name = models.CharField(max_length=200, null=True, blank=True)
    logo = models.ImageField(upload_to="school_logos/", null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    website = models.URLField(null=True, blank=True)
    email = models.EmailField(null=True, blank=True)
    approval_number = models.CharField(max_length=50, null=True, blank=True)
    active_currencies = models.JSONField(default=list)  # ex. ["USD", "CDF"]
    owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schools",
    )
    is_active = models.BooleanField(default=True)

    class Meta:
        verbose_name = "école"
        verbose_name_plural = "écoles"

    def __str__(self):
        return self.name

    def add_owner(self, owner):
        if owner and owner.role in OWNER_ROLES:
            self.owner = owner
            self.save(update_fields=["owner"])
        else:
            raise ValueError(
                "Propriétaire invalide. Doit être un utilisateur au rôle « promoteur »."
            )

    def remove_owner(self):
        self.owner = None
        self.save(update_fields=["owner"])


class SchoolYear(SchoolScopedModel):
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["school"], condition=models.Q(is_active=True),
                name="one_active_school_year_per_school",
            ),
            models.UniqueConstraint(
                fields=["school", "name"], name="unique_school_year_name",
            ),
        ]
        ordering = ["-start_date"]
        verbose_name = "année scolaire"
        verbose_name_plural = "années scolaires"

    def __str__(self):
        return f"{self.name} — {self.school.name}"

    @staticmethod
    def normalize_name(name):
        """« 2026–2027 », « 2026 / 2027 » → « 2026-2027 »."""
        value = re.sub(r"\s*[-–—/]\s*", "-", (name or "").strip())
        return re.sub(r"\s+", " ", value)

    @staticmethod
    def default_name(start_date, end_date):
        if start_date and end_date and start_date.year != end_date.year:
            return f"{start_date.year}-{end_date.year}"
        if start_date:
            return str(start_date.year)
        return ""

    def clean(self):
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError(
                "La date de fin doit être postérieure à la date de début."
            )

    def save(self, *args, **kwargs):
        self.name = self.normalize_name(self.name) or self.default_name(
            self.start_date, self.end_date
        )
        if self.is_active:
            SchoolYear.objects.filter(
                school_id=self.school_id, is_active=True
            ).exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)


class Feature(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)
    plans = models.ManyToManyField("Plan", related_name="features")

    class Meta:
        verbose_name = "fonctionnalité"
        verbose_name_plural = "fonctionnalités"

    def __str__(self):
        return self.name


class Subscription(TimeStampedModel):
    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="subscriptions"
    )
    plan = models.ForeignKey(
        Plan, on_delete=models.CASCADE, related_name="subscriptions"
    )
    class Status(models.TextChoices):
        TRIAL = "trial", "Essai"
        ACTIVE = "active", "Actif"
        SUSPENDED = "suspended", "Suspendu"
        CANCELLED = "cancelled", "Résilié"

    start_date = models.DateField()
    end_date = models.DateField()
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.ACTIVE
    )
    price = models.DecimalField(
        max_digits=12, decimal_places=2, null=True, blank=True,
        help_text="Prix convenu ; vide = prix du forfait.",
    )
    currency = models.CharField(
        max_length=3, choices=CURRENCY_CHOICES, null=True, blank=True
    )
    billing_cycle = models.CharField(
        max_length=10, choices=BillingCycle.choices, null=True, blank=True
    )
    notes = models.TextField(blank=True, default="")
    extra_features = models.ManyToManyField(
        "Feature", blank=True, related_name="extra_subscriptions"
    )

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "abonnement"
        verbose_name_plural = "abonnements"

    def __str__(self):
        return f"{self.school.name} - {self.plan.name}"

    def clean(self):
        if self.start_date and self.end_date and self.end_date < self.start_date:
            raise ValidationError(
                "La date de fin doit être postérieure à la date de début."
            )

    def save(self, *args, **kwargs):
        if self.plan_id:
            if self.price is None:
                self.price = self.plan.price
            if not self.currency:
                self.currency = self.plan.currency
            if not self.billing_cycle:
                self.billing_cycle = self.plan.billing_cycle
        super().save(*args, **kwargs)

    @property
    def is_active(self):
        from django.utils import timezone

        today = timezone.localdate()
        return (
            self.status in (self.Status.ACTIVE, self.Status.TRIAL)
            and self.start_date <= today <= self.end_date
        )


class SchoolSettings(SchoolScopedModel):
    """Configuration d'une école (seuils, politiques)."""

    class OverpaymentPolicy(models.TextChoices):
        REJECT = "reject", "Rejeter le paiement excédentaire"
        ALLOCATE_NEXT = "allocate_next", "Affecter à la rubrique de frais suivante"

    class OutflowApprovalMode(models.TextChoices):
        ALWAYS = "always", "Toutes les sorties sont validées par le promoteur"
        THRESHOLD = "threshold", "Seules les sorties au-delà du seuil sont validées"

    outflow_approval_mode = models.CharField(
        max_length=10,
        choices=OutflowApprovalMode.choices,
        default=OutflowApprovalMode.ALWAYS,
        help_text=(
            "Validation des sorties par le promoteur avant le décaissement par "
            "le percepteur : toujours, ou seulement au-delà du seuil."
        ),
    )

    outflow_approval_threshold_usd = models.DecimalField(
        max_digits=14, decimal_places=2, default=Decimal("500.00"),
        help_text=(
            "Mode « seuil » : sorties USD au-delà de ce montant soumises au "
            "promoteur (0 = aucune validation)."
        ),
    )
    outflow_approval_threshold_cdf = models.DecimalField(
        max_digits=14, decimal_places=2, default=0,
        help_text="Seuil CDF (0 = seuil USD converti au dernier taux de change).",
    )
    sensitive_actions_require_approval = models.BooleanField(
        default=True,
        help_text="Modifications/suppressions sensibles et extournes soumises au promoteur.",
    )
    revenue_split_personnel = models.DecimalField(
        max_digits=5, decimal_places=2, default=Decimal("60.00"),
        help_text="Part des frais scolaires affectée au personnel (le reste au fonctionnement).",
    )
    overpayment_policy = models.CharField(
        max_length=20,
        choices=OverpaymentPolicy.choices,
        default=OverpaymentPolicy.REJECT,
    )
    paper_size = models.CharField(
        max_length=20, choices=PaperSize.choices, default=PaperSize.THERMAL_80
    )
    paper_width_mm = models.DecimalField(
        max_digits=6, decimal_places=2, default=80
    )
    paper_height_mm = models.DecimalField(
        max_digits=7, decimal_places=2, null=True, blank=True
    )
    show_logo_on_documents = models.BooleanField(default=True)
    document_header = models.CharField(max_length=255, blank=True, default="")
    document_footer = models.CharField(max_length=255, blank=True, default="")

    class Meta:
        verbose_name = "paramètre de l'école"
        verbose_name_plural = "paramètres de l'école"

    def __str__(self):
        return f"Paramètres — {self.school.name}"

    @property
    def revenue_split_operations(self):
        return Decimal("100.00") - (self.revenue_split_personnel or Decimal("0"))

    def clean(self):
        if not Decimal("0") <= (self.revenue_split_personnel or 0) <= Decimal("100"):
            raise ValidationError(
                {"revenue_split_personnel": "Le pourcentage doit être compris entre 0 et 100."}
            )
