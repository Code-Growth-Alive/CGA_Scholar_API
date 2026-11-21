from decimal import Decimal

from django.db import migrations


def seed_rules(apps, schema_editor):
    School = apps.get_model("saas", "School")
    AllocationRule = apps.get_model("treasury", "AllocationRule")
    AllocationRuleLine = apps.get_model("treasury", "AllocationRuleLine")
    for school in School.objects.all():
        rule, _ = AllocationRule.objects.get_or_create(
            school_id=school.pk,
            code="SCHOOL_FEES",
            defaults={
                "label": "Frais scolaires",
                "source_type": "STUDENT_PAYMENT",
                "is_active": True,
            },
        )
        AllocationRuleLine.objects.get_or_create(
            rule_id=rule.pk,
            bucket="PERSONNEL",
            defaults={"percent": Decimal("60.00")},
        )
        AllocationRuleLine.objects.get_or_create(
            rule_id=rule.pk,
            bucket="OPERATIONS",
            defaults={"percent": Decimal("40.00")},
        )


def unseed_rules(apps, schema_editor):
    AllocationRule = apps.get_model("treasury", "AllocationRule")
    AllocationRule.objects.filter(code="SCHOOL_FEES").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("treasury", "0005_transaction_allocation_bucket_allocationrule_and_more"),
    ]

    operations = [migrations.RunPython(seed_rules, unseed_rules)]
