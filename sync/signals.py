from datetime import date, datetime, time
from decimal import Decimal
from uuid import UUID

from django.apps import apps
from django.db import models as django_models
from django.db import transaction
from django.db.models import signals

from .models import SyncChange

TRACKED_MODELS = (
    "academic.Student",
    "academic.Class",
    "academic.Staff",
    "attendance.AttendanceSession",
    "attendance.AttendanceLine",
    "fees.FeeItem",
    "fees.StudentDebt",
    "treasury.CashBox",
    "treasury.Transaction",
    "treasury.Allocation",
    "payroll.Payslip",
    "saas.SchoolYear",
)

ENTITY_NAMES = {
    "academic.Student": "student",
    "academic.Class": "class",
    "academic.Staff": "staff",
    "attendance.AttendanceSession": "attendance.session",
    "attendance.AttendanceLine": "attendance.line",
    "fees.FeeItem": "fee.item",
    "fees.StudentDebt": "fee.debt",
    "treasury.CashBox": "cashbox",
    "treasury.Transaction": "transaction",
    "treasury.Allocation": "allocation",
    "payroll.Payslip": "payslip",
    "saas.SchoolYear": "school.year",
}


def serialize(instance):
    data = {}
    for field in instance._meta.concrete_fields:
        if field.is_relation and field.auto_created:
            continue
        value = getattr(instance, field.attname, None)
        if isinstance(value, django_models.fields.files.FieldFile):
            value = value.name or None
        if isinstance(value, (datetime, date, time, Decimal, UUID)):
            value = str(value)
        data[field.name] = value
    return data


def _school_id(instance):
    school_id = getattr(instance, "school_id", None)
    if school_id:
        return school_id
    for relation in ("session", "payslip", "school_year", "source", "direction"):
        related = getattr(instance, relation, None)
        if related is not None:
            return getattr(related, "school_id", None)
    return None


def record_change(sender, instance, created, **kwargs):
    school_id = _school_id(instance)
    if school_id is None:
        return
    label = f"{sender._meta.app_label}.{sender.__name__}"
    with transaction.atomic():
        last = (
            SyncChange.objects.filter(
                school_id=school_id,
                entity=ENTITY_NAMES.get(label, label.lower()),
                entity_id=str(instance.pk),
            )
            .order_by("-revision")
            .first()
        )
        SyncChange.objects.create(
            school_id=school_id,
            entity=ENTITY_NAMES.get(label, label.lower()),
            entity_id=str(instance.pk),
            operation=(
                SyncChange.Operation.CREATE if created else SyncChange.Operation.UPDATE
            ),
            revision=(last.revision + 1) if last else 1,
            payload=serialize(instance),
        )


def record_delete(sender, instance, **kwargs):
    school_id = _school_id(instance)
    if school_id is None:
        return
    label = f"{sender._meta.app_label}.{sender.__name__}"
    with transaction.atomic():
        last = (
            SyncChange.objects.filter(
                school_id=school_id,
                entity=ENTITY_NAMES.get(label, label.lower()),
                entity_id=str(instance.pk),
            )
            .order_by("-revision")
            .first()
        )
        SyncChange.objects.create(
            school_id=school_id,
            entity=ENTITY_NAMES.get(label, label.lower()),
            entity_id=str(instance.pk),
            operation=SyncChange.Operation.DELETE,
            revision=(last.revision + 1) if last else 1,
            payload=serialize(instance),
        )


for _label in TRACKED_MODELS:
    _model = apps.get_model(_label)
    signals.post_save.connect(
        record_change, sender=_model, dispatch_uid=f"sync_post_save_{_label}"
    )
    signals.post_delete.connect(
        record_delete, sender=_model, dispatch_uid=f"sync_post_delete_{_label}"
    )
