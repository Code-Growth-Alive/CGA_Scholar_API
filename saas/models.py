import re
import uuid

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


class Sex(models.TextChoices):
    MALE = "male", "Masculin"
    FEMALE = "female", "Féminin"


class Plan(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name = "forfait"
        verbose_name_plural = "forfaits"

    def __str__(self):
        return self.name


class User(AbstractUser):
    email = models.EmailField("email address", max_length=254)

    class Role(models.TextChoices):
        PROMOTER = "promoter", "Promoteur"
        DIRECTOR = "director", "Directeur"
        SUPERVISOR = "supervisor", "Superviseur"
        CASHIER = "cashier", "Caissier"
        ACCOUNTANT = "accountant", "Comptable"
        CGA_ADMIN = "cga_admin", "Administrateur CGA"

    role = models.CharField(
        max_length=30, choices=Role.choices, null=True, blank=True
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

    @property
    def is_locked(self):
        from django.utils import timezone

        return bool(
            self.locked_until and self.locked_until > timezone.now()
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
    role = models.CharField(
        max_length=30, choices=User.Role.choices, null=True, blank=True
    )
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
        if owner and owner.role == User.Role.DIRECTOR:
            self.owner = owner
            self.save(update_fields=["owner"])
        else:
            raise ValueError(
                "Propriétaire invalide. Doit être un utilisateur au rôle « directeur »."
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

    def clean(self):
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError(
                "La date de fin doit être postérieure à la date de début."
            )

    def save(self, *args, **kwargs):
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
    start_date = models.DateField()
    end_date = models.DateField()
    extra_features = models.ManyToManyField(
        "Feature", blank=True, related_name="extra_subscriptions"
    )

    class Meta:
        ordering = ["-start_date"]
        verbose_name = "abonnement"
        verbose_name_plural = "abonnements"

    def __str__(self):
        return f"{self.school.name} - {self.plan.name}"

    @property
    def is_active(self):
        from django.utils import timezone

        today = timezone.now().date()
        return self.start_date <= today <= self.end_date


class SchoolSettings(SchoolScopedModel):
    """Configuration d'une école (seuils, politiques)."""

    class OverpaymentPolicy(models.TextChoices):
        REJECT = "reject", "Rejeter le paiement excédentaire"
        ALLOCATE_NEXT = "allocate_next", "Affecter à la rubrique de frais suivante"

    outflow_approval_threshold_usd = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
    )
    outflow_approval_threshold_cdf = models.DecimalField(
        max_digits=14, decimal_places=2, default=0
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
