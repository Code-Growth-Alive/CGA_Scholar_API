import re

from django.core.exceptions import ValidationError
from django.db import models
from django.utils import timezone

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import School, SchoolYear, User


class Direction(SchoolScopedModel):
    """Division de l'école : maternelle, primaire, secondaire."""

    class Code(models.TextChoices):
        KINDERGARTEN = "KINDERGARTEN", "Maternelle"
        PRIMARY = "PRIMARY", "Primaire"
        SECONDARY = "SECONDARY", "Secondaire"

    code = models.CharField(max_length=20, choices=Code.choices)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name = "direction"
        verbose_name_plural = "directions"
        unique_together = ["school", "code"]

    def __str__(self):
        return self.name


_LEVEL_SUFFIX = re.compile(
    r"^\s*(\d+)\s*(?:e|è|ème|eme|ième|ieme|er|ère|ere|re|è?me)?\.?\s*$",
    re.IGNORECASE,
)


def normalize_level(value):
    """« 5e », « 5ème », « 5 ème », « 1re », « 1er » → « 5 » / « 1 ».

    Les niveaux non numériques (ex. « Maternelle ») sont conservés tels quels.
    """
    if value is None:
        return None
    text = str(value).strip()
    if not text:
        return None
    match = _LEVEL_SUFFIX.match(text)
    if match is None:
        return text
    return match.group(1).lstrip("0") or "0"


class Class(TimeStampedModel):
    name = models.CharField(max_length=100)
    level = models.CharField(
        max_length=50, null=True, blank=True,
        help_text="Niveau affiché en chiffre (« 5 » et non « 5e » / « 5ème »).",
    )
    option = models.CharField(max_length=100, null=True, blank=True)
    direction = models.ForeignKey(
        Direction, on_delete=models.CASCADE, related_name="classes"
    )

    class Meta:
        verbose_name = "classe"
        verbose_name_plural = "classes"
        unique_together = ["direction", "name"]

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        self.level = normalize_level(self.level)
        super().save(*args, **kwargs)

    @property
    def display_name(self):
        """Libellé court : niveau en chiffre, option et direction (ex. « 5 Commerciale »)."""
        parts = [self.level or self.name]
        if self.option:
            parts.append(self.option)
        return " ".join(parts)


class Staff(User):
    """Employé de l'école. Les utilisateurs avec le rôle directeur/superviseur/caissier sont aussi du Personnel."""

    class StaffType(models.TextChoices):
        TEACHER = "teacher", "Enseignant"
        ADMIN = "admin", "Administratif"
        SUPPORT = "support", "Soutien"

    employee_number = models.CharField(max_length=20, unique=True)
    staff_type = models.CharField(
        max_length=10, choices=StaffType.choices, null=True, blank=True
    )
    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="staff_members"
    )
    direction = models.ForeignKey(
        Direction,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="staff_members",
        help_text="Vide = affecté à toutes les directions de l'école.",
    )
    hire_date = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to="staff_photos/", null=True, blank=True)

    class Meta:
        verbose_name = "personnel"
        verbose_name_plural = "personnel"

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.employee_number})"


class Student(User):
    """Élève de l'école disposant d'un compte de connexion."""

    matricule = models.CharField(max_length=20, unique=True)
    school = models.ForeignKey(
        School, on_delete=models.CASCADE, related_name="students"
    )
    birth_date = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to="student_photos/", null=True, blank=True)
    guardian_name = models.CharField(max_length=100, null=True, blank=True)
    guardian_phone = models.CharField(max_length=15, null=True, blank=True)

    class Meta:
        ordering = ["last_name", "first_name"]
        verbose_name = "élève"
        verbose_name_plural = "élèves"

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.matricule})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.matricule:
            self.matricule = f"ELV-{timezone.now().year}-{self.pk:05d}"
            super().save(update_fields=["matricule"])


class StudentClassHistory(models.Model):
    """Inscription de l'élève par classe et année scolaire (transferts, promotions)."""

    student = models.ForeignKey(
        Student, on_delete=models.CASCADE, related_name="class_history"
    )
    school_class = models.ForeignKey(
        Class, on_delete=models.CASCADE, related_name="student_history"
    )
    school_year = models.ForeignKey(
        SchoolYear, on_delete=models.CASCADE, related_name="student_history"
    )
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(
                fields=["student", "school_year"],
                condition=models.Q(end_date__isnull=True),
                name="one_current_enrollment_per_year",
            ),
        ]
        ordering = ["-start_date"]
        verbose_name = "historique de classe de l'élève"
        verbose_name_plural = "historiques de classes de l'élève"

    def __str__(self):
        return f"{self.student} → {self.school_class} ({self.school_year})"


class Assignment(TimeStampedModel):
    """Affectation d'un enseignant à une classe et à une matière pour une année scolaire."""

    staff = models.ForeignKey(
        Staff, on_delete=models.CASCADE, related_name="assignments"
    )
    school_class = models.ForeignKey(
        Class, on_delete=models.CASCADE, related_name="assignments"
    )
    subject = models.CharField(max_length=100, null=True, blank=True)
    school_year = models.ForeignKey(
        SchoolYear, on_delete=models.CASCADE, related_name="assignments"
    )

    class Meta:
        unique_together = ["staff", "school_class", "subject", "school_year"]
        verbose_name = "affectation"
        verbose_name_plural = "affectations"

    def __str__(self):
        return f"{self.staff} → {self.school_class} ({self.subject or '—'})"
