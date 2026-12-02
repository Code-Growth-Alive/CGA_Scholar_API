"""Cours, notes et horaires reportés à la prochaine version.

Voir docs/prochaine_version/cours_notes_horaires.patch pour les rétablir.
"""

from django.db import migrations


class Migration(migrations.Migration):

    dependencies = [
        ("academic", "0006_normalize_class_levels"),
    ]

    operations = [
        migrations.DeleteModel(name="ScheduleSlot"),
        migrations.DeleteModel(name="Grade"),
        migrations.DeleteModel(name="Course"),
    ]
