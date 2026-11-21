import csv
import io
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import transaction
from rest_framework import serializers

from academic.models import Staff, Student
from academic.serializers import StaffSerializer, StudentSerializer
from core.views import is_platform_admin
from fees.models import FeeItem, StudentDebt
from fees.serializers import StudentDebtSerializer
from saas.models import SchoolYear

from .models import BulkImportJob


def parse_csv(uploaded):
    content = uploaded.read().decode("utf-8-sig")
    reader = csv.DictReader(io.StringIO(content))
    if not reader.fieldnames:
        raise serializers.ValidationError({"file": "Fichier CSV vide ou sans en-tête."})
    return [
        {(key or "").strip(): (value or "").strip() for key, value in row.items()}
        for row in reader
    ]


def _required(row, field, errors):
    value = row.get(field, "").strip()
    if not value:
        errors[field] = "Champ obligatoire."
    return value


def validate_row(job, row, user):
    errors = {}
    normalized = {}
    school_id = job.school_id
    if job.kind == "students":
        for field in ("username", "first_name", "last_name"):
            normalized[field] = _required(row, field, errors)
        normalized["school"] = school_id
        for field in ("email", "phone", "address", "guardian_name", "guardian_phone"):
            if row.get(field):
                normalized[field] = row[field]
        if row.get("matricule"):
            normalized["matricule"] = row["matricule"]
        if row.get("password"):
            normalized["password"] = row["password"]
        if Student.objects.filter(username=normalized.get("username")).exists():
            errors["username"] = "Ce nom d'utilisateur existe déjà."
        if normalized.get("matricule") and Student.objects.filter(
            matricule=normalized["matricule"]
        ).exists():
            errors["matricule"] = "Ce matricule existe déjà."
    elif job.kind == "staff":
        for field in ("username", "first_name", "last_name", "employee_number"):
            normalized[field] = _required(row, field, errors)
        normalized["school"] = school_id
        if Staff.objects.filter(username=normalized.get("username")).exists():
            errors["username"] = "Ce nom d'utilisateur existe déjà."
        if Staff.objects.filter(
            employee_number=normalized.get("employee_number")
        ).exists():
            errors["employee_number"] = "Ce matricule existe déjà."
        if row.get("role") and not is_platform_admin(user):
            errors["role"] = "L'attribution d'un rôle est réservée à l'administrateur."
        else:
            normalized["role"] = row.get("role") or "teacher"
        for field in ("email", "phone", "address", "staff_type", "direction", "hire_date"):
            if row.get(field):
                normalized[field] = row[field]
        if row.get("password"):
            normalized["password"] = row["password"]
    else:
        student_ref = _required(row, "student", errors)
        fee_ref = _required(row, "fee_item", errors)
        year_ref = _required(row, "school_year", errors)
        amount = _required(row, "amount_due", errors)
        if amount:
            try:
                normalized["amount_due"] = str(Decimal(amount))
            except InvalidOperation:
                errors["amount_due"] = "Montant invalide."
        normalized["currency"] = (row.get("currency") or "USD").upper()[:3]
        student = Student.objects.filter(
            school_id=school_id, matricule=student_ref
        ).first() or Student.objects.filter(
            school_id=school_id, pk=student_ref if student_ref.isdigit() else -1
        ).first()
        if student is None:
            errors["student"] = "Élève introuvable dans cet établissement."
        else:
            normalized["student"] = student.pk
        fee = FeeItem.objects.filter(
            school_id=school_id, label__iexact=fee_ref
        ).first() or FeeItem.objects.filter(
            school_id=school_id, pk=fee_ref if fee_ref.isdigit() else -1
        ).first()
        if fee is None:
            errors["fee_item"] = "Rubrique introuvable dans cet établissement."
        else:
            normalized["fee_item"] = fee.pk
        year = SchoolYear.objects.filter(
            school_id=school_id, name__iexact=year_ref
        ).first() or SchoolYear.objects.filter(
            school_id=school_id, pk=year_ref if year_ref.isdigit() else -1
        ).first()
        if year is None:
            errors["school_year"] = "Année scolaire introuvable."
        else:
            normalized["school_year"] = year.pk
        if not errors and StudentDebt.objects.filter(
            student_id=normalized["student"],
            fee_item_id=normalized["fee_item"],
            school_year_id=normalized["school_year"],
        ).exists():
            errors["duplicate"] = "Cette dette existe déjà."
    return normalized, errors


def create_preview(job, rows, user):
    counts = {"VALID": 0, "ERROR": 0, "IMPORTED": 0}
    for index, row in enumerate(rows, start=2):
        normalized, errors = validate_row(job, row, user)
        status_value = "ERROR" if errors else "VALID"
        job.rows.create(
            row_number=index,
            raw=row,
            normalized=normalized,
            errors=errors,
            status=status_value,
        )
        counts[status_value] += 1
    job.summary = counts
    job.save(update_fields=["summary", "updated_at"])


def recalculate_summary(job):
    counts = {"VALID": 0, "ERROR": 0, "IMPORTED": 0}
    for row in job.rows.all():
        counts[row.status] += 1
    job.summary = counts
    job.save(update_fields=["summary", "updated_at"])


def commit_import(job, user):
    if job.status == BulkImportJob.Status.COMPLETED:
        raise serializers.ValidationError("Cet import est déjà terminé.")
    serializer_class = {
        BulkImportJob.Kind.STUDENTS: StudentSerializer,
        BulkImportJob.Kind.STAFF: StaffSerializer,
        BulkImportJob.Kind.DEBTS: StudentDebtSerializer,
    }[job.kind]
    for row in job.rows.filter(status="VALID").order_by("row_number"):
        try:
            with transaction.atomic():
                data = dict(row.normalized)
                data.pop("created_by", None)
                serializer = serializer_class(data=data)
                serializer.is_valid(raise_exception=True)
                instance = serializer.save()
                row.status = "IMPORTED"
                row.entity_id = str(instance.pk)
                row.errors = {}
                row.save(update_fields=["status", "entity_id", "errors"])
        except (serializers.ValidationError, DjangoValidationError, ValueError) as exc:
            row.status = "ERROR"
            row.errors = {"import": str(exc)[:500]}
            row.save(update_fields=["status", "errors"])
    recalculate_summary(job)
    job.status = (
        BulkImportJob.Status.COMPLETED
        if job.summary["ERROR"] == 0
        else BulkImportJob.Status.PARTIAL
    )
    job.save(update_fields=["status", "updated_at"])
    return job
