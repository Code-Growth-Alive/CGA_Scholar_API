"""Le directeur ne voit rien des finances (retour de test du 07/12/2026, A14).

Retire les permissions financières des définitions du rôle Directeur, globale
comme propres à un établissement (rubriques, barèmes, dettes, taux,
catégories de dépenses, caisses, opérations, clôtures, paie).
"""

from django.db import migrations

FINANCE_PERMISSION_PREFIXES = (
    "fees.", "debts.", "exchange_rates.", "expense_categories.", "cashboxes.",
    "finance.", "transactions.", "cash_closures.", "payroll.",
)


def strip_director_finance(apps, schema_editor):
    RoleDefinition = apps.get_model("saas", "RoleDefinition")
    for role in RoleDefinition.objects.filter(code="director"):
        permissions = list(role.permissions or [])
        kept = [
            code for code in permissions
            if not code.startswith(FINANCE_PERMISSION_PREFIXES)
        ]
        if kept != permissions:
            role.permissions = sorted(kept)
            role.save(update_fields=["permissions"])


class Migration(migrations.Migration):

    dependencies = [
        ("saas", "0015_remove_academic_permissions"),
    ]

    operations = [
        migrations.RunPython(strip_director_finance, migrations.RunPython.noop),
    ]
