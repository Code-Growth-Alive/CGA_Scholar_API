from django.db import models

from core.models import SchoolScopedModel


class BulkImportJob(SchoolScopedModel):
    class Kind(models.TextChoices):
        STUDENTS = "students", "Élèves"
        STAFF = "staff", "Personnel"
        DEBTS = "debts", "Dettes scolaires"

    class Status(models.TextChoices):
        VALIDATED = "VALIDATED", "Validé (aperçu)"
        COMPLETED = "COMPLETED", "Terminé"
        PARTIAL = "PARTIAL", "Partiel"

    kind = models.CharField(max_length=20, choices=Kind.choices)
    filename = models.CharField(max_length=255)
    status = models.CharField(max_length=20, choices=Status.choices)
    summary = models.JSONField(default=dict)

    class Meta:
        verbose_name = "import en masse"
        verbose_name_plural = "imports en masse"

    def __str__(self):
        return f"{self.get_kind_display()} — {self.filename}"


class BulkImportRow(models.Model):
    class Status(models.TextChoices):
        VALID = "VALID", "Valide"
        ERROR = "ERROR", "Erreur"
        IMPORTED = "IMPORTED", "Importé"

    job = models.ForeignKey(BulkImportJob, on_delete=models.CASCADE, related_name="rows")
    row_number = models.PositiveIntegerField()
    raw = models.JSONField(default=dict)
    normalized = models.JSONField(default=dict)
    errors = models.JSONField(default=dict)
    status = models.CharField(max_length=20, choices=Status.choices)
    entity_id = models.CharField(max_length=50, null=True, blank=True)

    class Meta:
        unique_together = ["job", "row_number"]
        ordering = ["row_number"]
        verbose_name = "ligne d'import"
        verbose_name_plural = "lignes d'import"

    def __str__(self):
        return f"Ligne {self.row_number} ({self.status})"
