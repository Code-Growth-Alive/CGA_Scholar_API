from django.db import models
from django.core.exceptions import ValidationError
from django.utils import timezone


class Teacher(models.Model):
    """Enseignant rattaché à un compte utilisateur."""

    user = models.OneToOneField(
        "users.User",
        on_delete=models.CASCADE,
        related_name="teacher_profile",
        verbose_name="utilisateur",
    )
    matricule = models.CharField("matricule", max_length=50, unique=True, blank=True)
    phone = models.CharField("téléphone", max_length=20, blank=True)
    school = models.ForeignKey(
        "schools.School",
        on_delete=models.CASCADE,
        related_name="teachers",
        verbose_name="école",
    )
    hire_date = models.DateField("date d'embauche", null=True, blank=True)
    is_active = models.BooleanField("actif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "enseignant"
        verbose_name_plural = "enseignants"
        ordering = ["matricule"]

    def __str__(self):
        return f"{self.user.get_full_name()} ({self.matricule})"

    def save(self, *args, **kwargs):
        if not self.matricule:
            self.matricule = self._generate_matricule()
        super().save(*args, **kwargs)

    @staticmethod
    def _generate_matricule():
        from django.utils import timezone
        year = timezone.now().year
        last = Teacher.objects.filter(
            matricule__startswith=f"ENS-{year}"
        ).order_by("-matricule").first()
        if last:
            last_num = int(last.matricule.split("-")[-1])
            new_num = last_num + 1
        else:
            new_num = 1
        return f"ENS-{year}-{new_num:04d}"


class TeacherAssignment(models.Model):
    """Affectation d'un enseignant à une classe pour une année scolaire."""

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="assignments",
        verbose_name="enseignant",
    )
    school_class = models.ForeignKey(
        "schools.SchoolClass",
        on_delete=models.CASCADE,
        related_name="teacher_assignments",
        verbose_name="classe",
    )
    subject = models.CharField("matière", max_length=100, blank=True)
    school_year = models.ForeignKey(
        "schools.SchoolYear",
        on_delete=models.CASCADE,
        related_name="teacher_assignments",
        verbose_name="année scolaire",
    )

    class Meta:
        verbose_name = "affectation"
        verbose_name_plural = "affectations"
        unique_together = ["teacher", "school_class", "school_year"]

    def __str__(self):
        return f"{self.teacher} → {self.school_class}"


class AttendanceSession(models.Model):
    """Session de présence créée par le proviseur pour une journée."""

    school = models.ForeignKey(
        "schools.School",
        on_delete=models.CASCADE,
        related_name="attendance_sessions",
        verbose_name="école",
    )
    school_year = models.ForeignKey(
        "schools.SchoolYear",
        on_delete=models.CASCADE,
        related_name="attendance_sessions",
        verbose_name="année scolaire",
    )
    date = models.DateField("date", default=timezone.now)
    created_by = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="created_sessions",
        verbose_name="créé par",
    )
    is_closed = models.BooleanField("clôturée", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "session de présence"
        verbose_name_plural = "sessions de présence"
        unique_together = ["school", "date"]
        ordering = ["-date"]

    def __str__(self):
        return f"Présences {self.date} — {self.school.name}"

    def clean(self):
        if self.is_closed and not self.pk:
            raise ValidationError("Impossible de créer une session déjà clôturée.")

    def close(self):
        self.is_closed = True
        self.save(update_fields=["is_closed"])


class TeacherAttendance(models.Model):
    """Pointage d'un enseignant pour une session donnée."""

    class Status(models.TextChoices):
        PRESENT = "present", "Présent"
        ABSENT = "absent", "Absent"
        RETARD = "retard", "Retard"

    session = models.ForeignKey(
        AttendanceSession,
        on_delete=models.CASCADE,
        related_name="attendances",
        verbose_name="session",
    )
    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="attendances",
        verbose_name="enseignant",
    )
    status = models.CharField(
        "statut",
        max_length=10,
        choices=Status.choices,
        default=Status.ABSENT,
    )
    arrival_time = models.TimeField(
        "heure d'arrivée",
        null=True,
        blank=True,
    )
    notes = models.TextField("observations", blank=True)
    recorded_by = models.ForeignKey(
        "users.User",
        on_delete=models.CASCADE,
        related_name="recorded_attendances",
        verbose_name="enregistré par",
    )
    recorded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "pointage"
        verbose_name_plural = "pointages"
        unique_together = ["session", "teacher"]

    def __str__(self):
        return f"{self.teacher} — {self.get_status_display()} ({self.session.date})"

    def clean(self):
        if self.status == self.Status.RETARD and not self.arrival_time:
            raise ValidationError("L'heure d'arrivée est obligatoire pour un retard.")
