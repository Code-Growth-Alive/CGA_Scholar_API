from django.conf import settings
from django.db import models


class TimeStampedModel(models.Model):
    """Base model with audit timestamps and creator tracking."""

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="%(class)s_created",
    )

    class Meta:
        abstract = True


class SchoolScopedQuerySet(models.QuerySet):
    def for_school(self, school):
        return self.filter(school=school)


class SchoolScopedManager(models.Manager):
    def get_queryset(self):
        return SchoolScopedQuerySet(self.model, using=self._db)

    def for_school(self, school):
        return self.get_queryset().for_school(school)


class SchoolScopedModel(TimeStampedModel):
    """Base model for every tenant-owned record."""

    school = models.ForeignKey(
        "saas.School",
        on_delete=models.CASCADE,
        related_name="%(class)ss",
    )

    objects = SchoolScopedManager()

    class Meta:
        abstract = True


class AuditLog(models.Model):
    """Immutable audit trail. Never editable, never deletable."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="audit_entries",
    )
    school = models.ForeignKey(
        "saas.School",
        on_delete=models.CASCADE,
        null=True,
        blank=True,
        related_name="audit_logs",
    )
    action = models.CharField(max_length=50)
    entity = models.CharField(max_length=100)
    entity_id = models.CharField(max_length=50)
    before = models.JSONField(null=True, blank=True)
    after = models.JSONField(null=True, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
        indexes = [
            models.Index(fields=["school", "entity", "entity_id"]),
        ]

    def __str__(self):
        return f"{self.action} {self.entity}#{self.entity_id}"

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("AuditLog entries are immutable.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("AuditLog entries cannot be deleted.")


class SequenceCounter(models.Model):
    """Gap-free numbering per scope and year (receipts, vouchers, payslips)."""

    scope = models.CharField(max_length=50)
    year = models.PositiveIntegerField()
    last_value = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ["scope", "year"]

    def __str__(self):
        return f"{self.scope}-{self.year}: {self.last_value}"

    @classmethod
    def next_value(cls, scope, year, padding=6):
        """Allocate the next number inside the caller's DB transaction.

        Must be called within transaction.atomic() with the row locked via
        select_for_update (no-op on SQLite; required on MySQL).
        """
        from django.db import transaction

        with transaction.atomic():
            counter, _ = cls.objects.select_for_update().get_or_create(
                scope=scope, year=year
            )
            counter.last_value += 1
            counter.save(update_fields=["last_value"])
            return f"{scope}-{year}-{counter.last_value:0{padding}d}"
