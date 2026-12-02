"""Retire des rôles les permissions des cours, notes et horaires (reportés à la
prochaine version)."""

from django.db import migrations

REMOVED = {
    "courses.view", "courses.manage",
    "grades.view", "grades.manage",
    "schedules.view", "schedules.manage",
}


def strip_permissions(apps, schema_editor):
    RoleDefinition = apps.get_model("saas", "RoleDefinition")
    for role in RoleDefinition.objects.all():
        permissions = set(role.permissions or [])
        if permissions & REMOVED:
            role.permissions = sorted(permissions - REMOVED)
            role.save(update_fields=["permissions"])


class Migration(migrations.Migration):

    dependencies = [
        ("saas", "0014_disbursement_workflow"),
    ]

    operations = [
        migrations.RunPython(strip_permissions, migrations.RunPython.noop),
    ]
