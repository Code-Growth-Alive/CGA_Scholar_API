from django.db import models


class ReceiptNumber(models.Model):
    """Numérotation centralisée des reçus et bons."""

    prefix = models.CharField("préfixe", max_length=10)
    year = models.PositiveIntegerField("année")
    last_number = models.PositiveIntegerField("dernier numéro", default=0)

    class Meta:
        unique_together = ["prefix", "year"]

    def __str__(self):
        return f"{self.prefix}-{self.year}-{self.last_number:04d}"

    def next_number(self):
        self.last_number += 1
        self.save(update_fields=["last_number"])
        return f"{self.prefix}-{self.year}-{self.last_number:04d}"
