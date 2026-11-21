import uuid

from django.conf import settings
from django.db import models

from core.models import SchoolScopedModel


class SyncDevice(SchoolScopedModel):
    device_id = models.UUIDField(default=uuid.uuid4, editable=False)
    label = models.CharField(max_length=100)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="sync_devices",
    )
    last_seen_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ["school", "device_id"]
        verbose_name = "appareil de synchronisation"
        verbose_name_plural = "appareils de synchronisation"

    def __str__(self):
        return f"{self.label} ({self.device_id})"


class SyncChange(SchoolScopedModel):
    class Operation(models.TextChoices):
        CREATE = "create", "Création"
        UPDATE = "update", "Modification"
        DELETE = "delete", "Suppression"

    entity = models.CharField(max_length=50)
    entity_id = models.CharField(max_length=50)
    operation = models.CharField(max_length=10, choices=Operation.choices)
    revision = models.PositiveBigIntegerField(default=1)
    payload = models.JSONField(default=dict)
    client_uuid = models.CharField(max_length=100, null=True, blank=True)

    class Meta:
        unique_together = ["school", "entity", "entity_id", "revision"]
        indexes = [
            models.Index(fields=["school", "entity", "entity_id"]),
            models.Index(fields=["school", "id"]),
        ]
        verbose_name = "changement de synchronisation"
        verbose_name_plural = "changements de synchronisation"

    def __str__(self):
        return f"{self.operation} {self.entity}#{self.entity_id}@{self.revision}"


class SyncBatch(SchoolScopedModel):
    class Status(models.TextChoices):
        APPLIED = "APPLIED", "Traité"
        PARTIAL = "PARTIAL", "Partiel"

    batch_id = models.CharField(max_length=100)
    device = models.ForeignKey(
        SyncDevice, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="batches",
    )
    status = models.CharField(max_length=20, choices=Status.choices)
    summary = models.JSONField(default=dict)

    class Meta:
        unique_together = ["school", "batch_id"]
        verbose_name = "lot de synchronisation"
        verbose_name_plural = "lots de synchronisation"

    def __str__(self):
        return f"Lot {self.batch_id} ({self.school})"


class SyncInboundRecord(models.Model):
    class Status(models.TextChoices):
        APPLIED = "APPLIED", "Appliqué"
        CONFLICT = "CONFLICT", "Conflit"
        REJECTED = "REJECTED", "Rejeté"

    batch = models.ForeignKey(SyncBatch, on_delete=models.CASCADE, related_name="records")
    client_uuid = models.CharField(max_length=100)
    entity = models.CharField(max_length=50)
    status = models.CharField(max_length=20, choices=Status.choices)
    entity_id = models.CharField(max_length=50, null=True, blank=True)
    detail = models.JSONField(default=dict)

    class Meta:
        unique_together = ["batch", "client_uuid"]
        verbose_name = "ligne de synchronisation"
        verbose_name_plural = "lignes de synchronisation"

    def __str__(self):
        return f"{self.entity} {self.client_uuid} {self.status}"


class SyncAppliedUuid(SchoolScopedModel):
    """Empreinte client→serveur pour refuser les réplays entre deux lots."""

    client_uuid = models.CharField(max_length=100)
    entity = models.CharField(max_length=50)
    entity_id = models.CharField(max_length=50)

    class Meta:
        unique_together = ["school", "client_uuid"]
        verbose_name = "identifiant client synchronisé"
        verbose_name_plural = "identifiants clients synchronisés"

    def __str__(self):
        return f"{self.client_uuid} → {self.entity}#{self.entity_id}"
