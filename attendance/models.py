from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import User


class AttendanceSession(SchoolScopedModel):
    """Une séance par direction par jour, ouverte par le superviseur."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Ouverte"
        VALIDATED = "VALIDATED", "Validée"

    direction = models.ForeignKey(
        "academic.Direction", on_delete=models.CASCADE, related_name="attendance_sessions"
    )
    school_year = models.ForeignKey(
        "saas.SchoolYear", on_delete=models.PROTECT, related_name="attendance_sessions"
    )
    date = models.DateField(default=timezone.localdate)
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.OPEN
    )
    opened_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="attendance_sessions_opened"
    )
    validated_at = models.DateTimeField(null=True, blank=True)
    validated_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        related_name="attendance_sessions_validated",
    )
    holiday_override = models.BooleanField(default=False)

    class Meta:
        unique_together = ["direction", "date"]
        ordering = ["-date"]
        verbose_name = "séance de présence"
        verbose_name_plural = "séances de présence"

    def __str__(self):
        return f"Séance de présence {self.date} — {self.direction}"

    @property
    def is_locked(self):
        return self.status == self.Status.VALIDATED

    def validate(self, user):
        if self.is_locked:
            raise ValidationError("La séance est déjà validée.")
        self.status = self.Status.VALIDATED
        self.validated_at = timezone.now()
        self.validated_by = user
        self.save(update_fields=["status", "validated_at", "validated_by"])

    def unlock(self, user):
        if not self.is_locked:
            raise ValidationError("La séance n'est pas validée.")
        self.status = self.Status.OPEN
        self.validated_at = None
        self.validated_by = None
        self.save(update_fields=["status", "validated_at", "validated_by"])

    def generate_lines(self):
        """Crée une ligne pour chaque enseignant actif de cette direction.

        Un enseignant sans direction explicite (Staff.direction nul)
        apparaît dans toutes les directions de l'école.
        """
        from academic.models import Staff

        teachers = Staff.objects.filter(
            school_id=self.school_id,
            staff_type=Staff.StaffType.TEACHER,
            is_active=True,
        ).filter(models.Q(direction=self.direction) | models.Q(direction__isnull=True))
        existing = set(self.lines.values_list("staff_id", flat=True))
        AttendanceLine.objects.bulk_create(
            [
                AttendanceLine(session=self, staff=teacher)
                for teacher in teachers
                if teacher.pk not in existing
            ]
        )


class AttendanceLine(models.Model):
    """La présence d'un enseignant pour une séance."""

    class Status(models.TextChoices):
        PRESENT = "PRESENT", "Présent"
        ABSENT = "ABSENT", "Absent"
        LATE = "LATE", "En retard"

    session = models.ForeignKey(
        AttendanceSession, on_delete=models.CASCADE, related_name="lines"
    )
    staff = models.ForeignKey(
        "academic.Staff", on_delete=models.CASCADE, related_name="attendance_lines"
    )
    status = models.CharField(
        max_length=10, choices=Status.choices, default=Status.ABSENT
    )
    arrival_time = models.TimeField(null=True, blank=True)
    reason = models.CharField(max_length=255, null=True, blank=True)

    class Meta:
        unique_together = ["session", "staff"]
        verbose_name = "ligne de présence"
        verbose_name_plural = "lignes de présence"

    def __str__(self):
        return f"{self.staff} — {self.get_status_display()} ({self.session.date})"

    def clean(self):
        if self.status == self.Status.LATE and not self.arrival_time:
            raise ValidationError(
                "Le champ arrival_time est requis lorsque le statut est LATE."
            )
        if self.session.is_locked:
            raise ValidationError(
                "La séance est validée ; utilisez une correction de présence à la place."
            )


class AttendanceCorrection(TimeStampedModel):
    """Modification d'une ligne après validation, conservée pour audit."""

    line = models.ForeignKey(
        AttendanceLine, on_delete=models.CASCADE, related_name="corrections"
    )
    old_status = models.CharField(max_length=10, choices=AttendanceLine.Status.choices)
    new_status = models.CharField(max_length=10, choices=AttendanceLine.Status.choices)
    reason = models.CharField(max_length=255)
    corrected_by = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, related_name="attendance_corrections"
    )
    corrected_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "correction de présence"
        verbose_name_plural = "corrections de présence"

    def __str__(self):
        return f"Correction {self.line_id}: {self.old_status} → {self.new_status}"


ATTENDANCE_SESSION_STATUS_CHOICES = AttendanceSession.Status
ATTENDANCE_LINE_STATUS_CHOICES = AttendanceLine.Status


def attendance_rate(lines, period_start=None, period_end=None):
    """(présents + en retard) / total des lignes de présence sur la période.

    Les retards sont comptés à part.
    """
    qs = lines
    if period_start:
        qs = qs.filter(session__date__gte=period_start)
    if period_end:
        qs = qs.filter(session__date__lte=period_end)
    total = qs.count()
    if total == 0:
        return 0.0
    attended = qs.filter(
        status__in=[AttendanceLine.Status.PRESENT, AttendanceLine.Status.LATE]
    ).count()
    return attended / total
