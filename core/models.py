from django.conf import settings
from django.db import models


class TimeStampedModel(models.Model):
    """Modèle de base avec horodatage d'audit et suivi du créateur."""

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
    """Modèle de base pour tout enregistrement appartenant à un établissement."""

    school = models.ForeignKey(
        "saas.School",
        on_delete=models.CASCADE,
        related_name="%(class)ss",
    )

    objects = SchoolScopedManager()

    class Meta:
        abstract = True


class AuditLog(models.Model):
    """Piste d'audit immuable. Jamais modifiable, jamais supprimable."""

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
    entity_repr = models.CharField(
        max_length=255, blank=True, default="",
        help_text="Libellé lisible de l'objet au moment de l'opération.",
    )
    before = models.JSONField(null=True, blank=True)
    after = models.JSONField(null=True, blank=True)
    ip = models.GenericIPAddressField(null=True, blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-timestamp"]
        verbose_name = "Journal d'audit"
        verbose_name_plural = "Journaux d'audit"
        indexes = [
            models.Index(fields=["school", "entity", "entity_id"]),
        ]

    def __str__(self):
        return f"{self.action} {self.entity}#{self.entity_id}"

    def save(self, *args, **kwargs):
        if self.pk:
            raise ValueError("Les entrées du journal d'audit sont immuables.")
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValueError("Les entrées du journal d'audit ne peuvent pas être supprimées.")


class SequenceCounter(models.Model):
    """Numérotation sans trou par portée et par année (reçus, bordereaux, fiches de paie)."""

    scope = models.CharField(max_length=50)
    year = models.PositiveIntegerField()
    last_value = models.PositiveIntegerField(default=0)

    class Meta:
        unique_together = ["scope", "year"]
        verbose_name = "Compteur de séquence"
        verbose_name_plural = "Compteurs de séquence"

    def __str__(self):
        return f"{self.scope}-{self.year}: {self.last_value}"

    @classmethod
    def next_value(cls, scope, year, padding=6):
        """Alloue le prochain numéro dans la transaction de l'appelant.

        Doit être appelé dans transaction.atomic() avec la ligne verrouillée via
        select_for_update (sans effet sur SQLite ; requis sur MySQL).
        """
        from django.db import transaction

        with transaction.atomic():
            counter, _ = cls.objects.select_for_update().get_or_create(
                scope=scope, year=year
            )
            counter.last_value += 1
            counter.save(update_fields=["last_value"])
            return f"{scope}-{year}-{counter.last_value:0{padding}d}"


class ApprovalRequest(models.Model):
    """Demande d'approbation d'une opération sensible, tranchée par le promoteur."""

    class Action(models.TextChoices):
        UPDATE = "update", "Modification"
        DELETE = "delete", "Suppression"
        REVERSE = "reverse", "Extourne"
        DISCOUNT = "discount", "Remise"

    class Status(models.TextChoices):
        PENDING = "PENDING", "En attente"
        APPROVED = "APPROVED", "Approuvée"
        REJECTED = "REJECTED", "Rejetée"
        FAILED = "FAILED", "Échec de l'exécution"
        CANCELLED = "CANCELLED", "Annulée"

    school = models.ForeignKey(
        "saas.School", on_delete=models.CASCADE, related_name="approval_requests"
    )
    action = models.CharField(max_length=20, choices=Action.choices)
    entity = models.CharField(max_length=100, help_text="app_label.Model")
    entity_id = models.CharField(max_length=50)
    entity_repr = models.CharField(max_length=255, blank=True, default="")
    payload = models.JSONField(default=dict, blank=True)
    reason = models.CharField(max_length=255, blank=True, default="")
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.PENDING
    )
    requested_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True,
        related_name="approval_requests",
    )
    requested_at = models.DateTimeField(auto_now_add=True)
    decided_by = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="approval_decisions",
    )
    decided_at = models.DateTimeField(null=True, blank=True)
    decision_note = models.CharField(max_length=255, blank=True, default="")
    result = models.JSONField(null=True, blank=True)

    class Meta:
        ordering = ["-requested_at"]
        verbose_name = "demande d'approbation"
        verbose_name_plural = "demandes d'approbation"
        indexes = [models.Index(fields=["school", "status"])]
        constraints = [
            # Une seule demande d'extourne / de suppression en attente par pièce
            # (un 2e envoi, même simultané, est refusé par la base).
            models.UniqueConstraint(
                fields=["entity", "entity_id", "action"],
                condition=models.Q(status="PENDING", action__in=["reverse", "delete"]),
                name="unique_pending_approval_per_entity_action",
            )
        ]

    def __str__(self):
        return f"{self.get_action_display()} {self.entity}#{self.entity_id} ({self.status})"
