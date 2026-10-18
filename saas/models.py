from django.contrib.auth.models import AbstractUser
from django.core.exceptions import ValidationError
from django.db import models

from core.models import SchoolScopedModel, TimeStampedModel

class Currency(models.TextChoices):
    USD = "USD", "US Dollar"
    CDF = "CDF", "Congolese Franc"


CURRENCY_CHOICES = Currency.choices


class Sex(models.TextChoices):
    MALE = "male", "Male"
    FEMALE = "female", "Female"


class Plan(models.Model):
    code = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)

    def __str__(self):
        return self.name


class User(AbstractUser):
    class Role(models.TextChoices):
        PROMOTER = "promoter", "Promoter"
        DIRECTOR = "director", "Director"
        SUPERVISOR = "supervisor", "Supervisor"
        CASHIER_PRIMARY = "cashier_primary", "Cashier (primary)"
        CASHIER_SECONDARY = "cashier_secondary", "Cashier (secondary)"
        ACCOUNTANT = "accountant", "Accountant"
        CGA_ADMIN = "cga_admin", "CGA admin"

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

    def __str__(self):
        return self.get_full_name() or self.username

    @property
    def is_locked(self):
        from django.utils import timezone

        return bool(
            self.locked_until and self.locked_until > timezone.now()
        )


class School(TimeStampedModel):
    name = models.CharField(max_length=100)
    legal_name = models.CharField(max_length=200, null=True, blank=True)
    logo = models.ImageField(upload_to="school_logos/", null=True, blank=True)
    address = models.CharField(max_length=255, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    website = models.URLField(null=True, blank=True)
    approval_number = models.CharField(max_length=50, null=True, blank=True)
    active_currencies = models.JSONField(default=list)  # e.g. ["USD", "CDF"]
    owner = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="schools",
    )
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

    def add_owner(self, owner):
        if owner and owner.role == User.Role.DIRECTOR:
            self.owner = owner
            self.save(update_fields=["owner"])
        else:
            raise ValueError("Invalid owner. Must be a user with role 'director'.")

    def remove_owner(self):
        self.owner = None
        self.save(update_fields=["owner"])


class SchoolYear(SchoolScopedModel):
    name = models.CharField(max_length=100)
    start_date = models.DateField()
    end_date = models.DateField()
    is_active = models.BooleanField(default=False)

    class Meta:
        unique_together = ["school", "name"]
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.name} — {self.school.name}"

    def clean(self):
        if self.start_date and self.end_date and self.end_date <= self.start_date:
            raise ValidationError("end_date must be after start_date.")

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

    def __str__(self):
        return f"{self.school.name} - {self.plan.name}"

    @property
    def is_active(self):
        from django.utils import timezone

        today = timezone.now().date()
        return self.start_date <= today <= self.end_date


class SchoolSettings(SchoolScopedModel):
    """Per-school configuration (thresholds, policies)."""

    class OverpaymentPolicy(models.TextChoices):
        REJECT = "reject", "Reject overpayment"
        ALLOCATE_NEXT = "allocate_next", "Allocate to next fee item"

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

    class Meta:
        verbose_name_plural = "school settings"

    def __str__(self):
        return f"Settings — {self.school.name}"
