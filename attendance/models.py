from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import User


class AttendanceSession(SchoolScopedModel):
    """One session per direction per day, opened by the Supervisor."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        VALIDATED = "VALIDATED", "Validated"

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

    def __str__(self):
        return f"Attendance {self.date} — {self.direction}"

    @property
    def is_locked(self):
        return self.status == self.Status.VALIDATED

    def validate(self, user):
        if self.is_locked:
            raise ValidationError("Session already validated.")
        self.status = self.Status.VALIDATED
        self.validated_at = timezone.now()
        self.validated_by = user
        self.save(update_fields=["status", "validated_at", "validated_by"])

    def unlock(self, user):
        if not self.is_locked:
            raise ValidationError("Session is not validated.")
        self.status = self.Status.OPEN
        self.validated_at = None
        self.validated_by = None
        self.save(update_fields=["status", "validated_at", "validated_by"])

    def generate_lines(self):
        """Create a line for every active teacher of this direction.

        A teacher without an explicit direction (Staff.direction null)
        appears in every direction of the school.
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
    """One teacher's attendance for a session."""

    class Status(models.TextChoices):
        PRESENT = "PRESENT", "Present"
        ABSENT = "ABSENT", "Absent"
        LATE = "LATE", "Late"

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

    def __str__(self):
        return f"{self.staff} — {self.get_status_display()} ({self.session.date})"

    def clean(self):
        if self.status == self.Status.LATE and not self.arrival_time:
            raise ValidationError("arrival_time is required when status is LATE.")
        if self.session.is_locked:
            raise ValidationError(
                "Session is validated; use an AttendanceCorrection instead."
            )


class AttendanceCorrection(TimeStampedModel):
    """Post-validation change of a line, kept for audit."""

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

    def __str__(self):
        return f"Correction {self.line_id}: {self.old_status} → {self.new_status}"


def attendance_rate(lines, period_start=None, period_end=None):
    """(present + late) / total lines in period. Late reported separately."""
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
