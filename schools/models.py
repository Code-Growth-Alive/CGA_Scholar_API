from django.db import models


class School(models.Model):
    """Établissement scolaire."""

    class SchoolType(models.TextChoices):
        MATERNELLE = "maternelle", "Maternelle"
        PRIMAIRE = "primaire", "Primaire"
        SECONDAIRE = "secondaire", "Secondaire"
        COMBINE = "combine", "Combiné"

    name = models.CharField("nom", max_length=255, unique=True)
    address = models.TextField("adresse", blank=True)
    phone = models.CharField("téléphone", max_length=20, blank=True)
    email = models.EmailField("email", blank=True)
    logo = models.ImageField("logo", upload_to="schools/logos/", blank=True)
    school_type = models.CharField(
        "type d'école",
        max_length=20,
        choices=SchoolType.choices,
    )
    is_active = models.BooleanField("actif", default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "école"
        verbose_name_plural = "écoles"
        ordering = ["name"]

    def __str__(self):
        return self.name


class SchoolYear(models.Model):
    """Année scolaire."""

    school = models.ForeignKey(
        School,
        on_delete=models.CASCADE,
        related_name="years",
        verbose_name="école",
    )
    name = models.CharField("nom", max_length=50)
    start_date = models.DateField("date de début")
    end_date = models.DateField("date de fin")
    is_active = models.BooleanField("en cours", default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "année scolaire"
        verbose_name_plural = "années scolaires"
        unique_together = ["school", "name"]
        ordering = ["-start_date"]

    def __str__(self):
        return f"{self.name} — {self.school.name}"

    def save(self, *args, **kwargs):
        if self.is_active:
            SchoolYear.objects.filter(
                school=self.school, is_active=True
            ).exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)


class SchoolClass(models.Model):
    """Classe / promotion."""

    school_year = models.ForeignKey(
        SchoolYear,
        on_delete=models.CASCADE,
        related_name="classes",
        verbose_name="année scolaire",
    )
    name = models.CharField("nom", max_length=50)
    level = models.CharField("niveau", max_length=50, blank=True)
    section = models.CharField("section", max_length=10, blank=True)
    school_type = models.CharField(
        "type",
        max_length=20,
        choices=School.SchoolType.choices,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "classe"
        verbose_name_plural = "classes"
        unique_together = ["school_year", "name"]
        ordering = ["name"]

    def __str__(self):
        return f"{self.name} ({self.school_year.name})"
