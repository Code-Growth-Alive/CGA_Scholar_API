from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import User


class FingerprintTemplate(SchoolScopedModel):
    """Modèle de gabarit d'empreinte digitale pour l'authentification par biométrie."""

    class Algorithm(models.TextChoices):
        MINDTCT = "MINDTCT", "NBIS MINDTCT"
        FINGERNET = "FINGERNET", "FingerNet"
        AFIS = "AFIS", "afis (communautaire)"
        BUILTIN = "BUILTIN", "Intégré"
        OTHER = "OTHER", "Autre"

    staff = models.ForeignKey(
        "academic.Staff",
        on_delete=models.CASCADE,
        related_name="fingerprint_templates",
    )
    template_data = models.TextField(
        help_text="Gabarit sérialisé (base64/JSON/minuties)."
    )
    image_hash = models.CharField(max_length=64, null=True, blank=True)
    algorithm = models.CharField(
        max_length=20, choices=Algorithm.choices, default=Algorithm.MINDTCT
    )
    quality = models.IntegerField(null=True, blank=True)
    minutiae_count = models.IntegerField(null=True, blank=True)
    is_active = models.BooleanField(default=True)
    is_primary = models.BooleanField(default=True)
    enrolled_by = models.ForeignKey(
        User,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="fingerprint_templates_enrolled",
    )
    enrolled_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "gabarit d'empreinte"
        verbose_name_plural = "gabarits d'empreintes"
        ordering = ["-enrolled_at"]

    def __str__(self):
        return f"Empreinte {self.staff} ({self.algorithm})"

    def clean(self):
        if self.staff_id and self.school_id and self.staff.school_id != self.school_id:
            raise ValidationError(
                "Le personnel et le gabarit doivent appartenir à la même école."
            )

    def save(self, *args, **kwargs):
        from fingerprint_reader.security import encrypt_template

        if self.template_data:
            self.template_data = encrypt_template(self.template_data)
        super().save(*args, **kwargs)

    @property
    def decrypted_template_data(self):
        from fingerprint_reader.security import decrypt_template

        return decrypt_template(self.template_data)

    def sync_user_biometric(self):
        """Met à jour le résumé biométrique de l'utilisateur Staff associé."""
        import json

        from academic.models import Staff

        if not self.staff_id:
            return
        Staff.objects.filter(pk=self.staff_id).update(
            biometric_data=json.dumps(
                {
                    "template_id": self.id,
                    "algorithm": self.algorithm,
                    "image_hash": self.image_hash,
                    "quality": self.quality,
                }
            )
        )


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


class AttendancePeriod(models.TextChoices):
    """Granularité de regroupement des feuilles de présence calculées."""

    DAY = "day", "Journalière"
    WEEK = "week", "Hebdomadaire"
    MONTH = "month", "Mensuelle"


def _period_key(d, period):
    """Clé de regroupement et libellé de période pour une date."""
    if period == AttendancePeriod.WEEK:
        iso = d.isocalendar()
        return f"{iso.year}-W{iso.week:02d}"
    if period == AttendancePeriod.MONTH:
        return d.strftime("%Y-%m")
    return d.isoformat()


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


def build_attendance_report(
    lines,
    period=AttendancePeriod.DAY,
    period_start=None,
    period_end=None,
    staff=None,
    direction=None,
):
    """Feuille de présence calculée à partir des lignes quotidiennes.

    Regroupe les lignes par période (`day`, `week`, `month`) et calcule, par
    enseignant, les compteurs présent/absent/retard ainsi que le taux de
    présence. Aucune donnée n'est persistée : la feuille est dérivée des
    sessions journalières existantes.
    """
    qs = lines
    if period_start:
        qs = qs.filter(session__date__gte=period_start)
    if period_end:
        qs = qs.filter(session__date__lte=period_end)
    if staff is not None:
        qs = qs.filter(staff=staff)
    if direction is not None:
        qs = qs.filter(session__direction=direction)

    qs = qs.select_related("staff", "session").order_by(
        "session__date", "staff__id"
    )

    present = AttendanceLine.Status.PRESENT
    absent = AttendanceLine.Status.ABSENT
    late = AttendanceLine.Status.LATE

    buckets = {}
    for line in qs:
        key = _period_key(line.session.date, period)
        bucket = buckets.setdefault(
            key,
            {"period": key, "start_date": None, "end_date": None, "staff": {}},
        )
        d = line.session.date
        if bucket["start_date"] is None or d < bucket["start_date"]:
            bucket["start_date"] = d
        if bucket["end_date"] is None or d > bucket["end_date"]:
            bucket["end_date"] = d

        entry = bucket["staff"].setdefault(
            line.staff_id,
            {
                "staff": line.staff_id,
                "staff_name": str(line.staff),
                "present": 0,
                "absent": 0,
                "late": 0,
                "total": 0,
            },
        )
        entry["total"] += 1
        if line.status == present:
            entry["present"] += 1
        elif line.status == late:
            entry["late"] += 1
        elif line.status == absent:
            entry["absent"] += 1

    if period == AttendancePeriod.WEEK:
        ordered = sorted(buckets.values(), key=lambda b: b["start_date"])
    elif period == AttendancePeriod.MONTH:
        ordered = sorted(buckets.values(), key=lambda b: b["period"])
    else:
        ordered = sorted(buckets.values(), key=lambda b: b["period"], reverse=True)

    report = []
    for bucket in ordered:
        staff_rows = []
        for entry in bucket["staff"].values():
            attended = entry["present"] + entry["late"]
            entry["rate"] = attended / entry["total"] if entry["total"] else 0.0
            staff_rows.append(entry)
        staff_rows.sort(key=lambda e: e["staff_name"])
        bucket["staff"] = staff_rows
        report.append(bucket)
    return report
