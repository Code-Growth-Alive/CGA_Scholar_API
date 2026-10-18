from django.db import models
from django.utils import timezone

from core.models import SchoolScopedModel, TimeStampedModel
from saas.models import School, SchoolYear, User


class Direction(SchoolScopedModel):
    """School division: kindergarten, primary, secondary."""

    class Code(models.TextChoices):
        KINDERGARTEN = "KINDERGARTEN", "Kindergarten"
        PRIMARY = "PRIMARY", "Primary"
        SECONDARY = "SECONDARY", "Secondary"

    code = models.CharField(max_length=20, choices=Code.choices)
    name = models.CharField(max_length=100)
    description = models.TextField(null=True, blank=True)

    class Meta:
        verbose_name_plural = "directions"
        unique_together = ["school", "code"]

    def __str__(self):
        return self.name


class Class(TimeStampedModel):
    name = models.CharField(max_length=100)
    level = models.CharField(max_length=50, null=True, blank=True)
    option = models.CharField(max_length=100, null=True, blank=True)
    direction = models.ForeignKey(
        Direction, on_delete=models.CASCADE, related_name="classes"
    )

    class Meta:
        verbose_name_plural = "classes"
        unique_together = ["direction", "name"]

    def __str__(self):
        return self.name


class Staff(User):
    """School employee. Users with role director/supervisor/cashier are Staff too."""

    class StaffType(models.TextChoices):
        TEACHER = "teacher", "Teacher"
        ADMIN = "admin", "Admin"
        SUPPORT = "support", "Support"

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
        help_text="Null = assigned to every direction of the school.",
    )
    hire_date = models.DateField(null=True, blank=True)
    photo = models.ImageField(upload_to="staff_photos/", null=True, blank=True)

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.employee_number})"


class Student(User):
    """School student with a login-capable account."""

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

    def __str__(self):
        return f"{self.get_full_name() or self.username} ({self.matricule})"

    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.matricule:
            self.matricule = f"ELV-{timezone.now().year}-{self.pk:05d}"
            super().save(update_fields=["matricule"])


class StudentClassHistory(models.Model):
    """Student enrollment per class and school year (transfers, promotions)."""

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
        unique_together = ["student", "school_year"]
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.student} → {self.school_class} ({self.school_year})"


class Assignment(TimeStampedModel):
    """Teacher assignment to a class and subject for a school year."""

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

    def __str__(self):
        return f"{self.staff} → {self.school_class} ({self.subject or '—'})"
