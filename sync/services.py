import logging

from django.apps import apps
from django.core.exceptions import ValidationError as DjangoValidationError
from django.db import IntegrityError, transaction
from rest_framework import serializers

from academic.serializers import StudentSerializer
from attendance.models import AttendanceSession
from attendance.serializers import AttendanceLineSerializer
from core.views import resolve_related_school
from treasury.serializers import TransactionSerializer

from .models import SyncAppliedUuid, SyncChange

logger = logging.getLogger(__name__)

ENTITY_MODELS = {
    "student": "academic.Student",
    "attendance.line": "attendance.AttendanceLine",
    "transaction": "treasury.Transaction",
}
ENTITY_SERIALIZERS = {
    "student": StudentSerializer,
    "attendance.line": AttendanceLineSerializer,
    "transaction": TransactionSerializer,
}
IMMUTABLE_ENTITIES = {"transaction", "allocation", "payslip"}


class SyncChangeInputSerializer(serializers.Serializer):
    client_uuid = serializers.CharField(max_length=100)
    entity = serializers.ChoiceField(choices=list(ENTITY_MODELS))
    operation = serializers.ChoiceField(
        choices=[SyncChange.Operation.CREATE, SyncChange.Operation.UPDATE]
    )
    server_id = serializers.IntegerField(required=False)
    base_revision = serializers.IntegerField(required=False, min_value=0)
    payload = serializers.DictField()


class SyncBatchInputSerializer(serializers.Serializer):
    batch_id = serializers.CharField(max_length=100)
    device_id = serializers.UUIDField(required=False)
    changes = SyncChangeInputSerializer(many=True)


def current_revision(school_id, entity, entity_id):
    change = (
        SyncChange.objects.filter(
            school_id=school_id, entity=entity, entity_id=str(entity_id)
        )
        .order_by("-revision")
        .first()
    )
    return change.revision if change else 0


def validate_school_fks(school_id, entity, payload):
    model = apps.get_model(ENTITY_MODELS[entity])
    for field in model._meta.concrete_fields:
        if not field.is_relation or field.name not in payload:
            continue
        value = payload[field.name]
        if value is None or not hasattr(field.related_model, "school"):
            continue
        related_school = resolve_related_school(
            field.related_model._meta.app_label, field.related_model.__name__, value
        )
        if related_school != school_id:
            raise serializers.ValidationError(
                {field.name: "Cet objet appartient à un autre établissement."}
            )
    if entity == "attendance.line":
        session = AttendanceSession.objects.filter(
            pk=payload.get("session"), school_id=school_id
        ).first()
        if session is None:
            raise serializers.ValidationError(
                {"session": "Cette séance n'existe pas dans cet établissement."}
            )


# Permission requise pour synchroniser chaque entité.
ENTITY_PERMISSIONS = {
    "student": "students.manage",
    "transaction": "finance.inflow",
    "attendance.line": "attendance.manage",
}


def apply_change(school_id, user, change, permissions=None):
    entity = change["entity"]
    operation = change["operation"]
    client_uuid = change["client_uuid"]

    needed = ENTITY_PERMISSIONS.get(entity)
    if permissions is not None and needed and needed not in permissions:
        return {
            "status": "REJECTED",
            "entity_id": None,
            "detail": {"message": "Votre rôle ne permet pas de synchroniser cette donnée."},
        }

    existing = SyncAppliedUuid.objects.filter(
        school_id=school_id, client_uuid=client_uuid
    ).first()
    if existing:
        return {
            "status": "APPLIED",
            "entity_id": existing.entity_id,
            "detail": {"duplicate": True, "message": "Déjà appliqué (idempotence)."},
        }

    if entity in IMMUTABLE_ENTITIES and operation != "create":
        return {
            "status": "REJECTED",
            "entity_id": None,
            "detail": {"message": "Cette entité est immuable ; aucune modification n'est acceptée."},
        }

    model = apps.get_model(ENTITY_MODELS[entity])
    instance = None
    if change.get("server_id"):
        instance = model.objects.filter(
            pk=change["server_id"], **({"school_id": school_id} if hasattr(model, "school_id") else {})
        ).first()
        if instance is None:
            return {
                "status": "REJECTED",
                "entity_id": None,
                "detail": {"message": "Objet serveur introuvable dans cet établissement."},
            }
        revision = current_revision(school_id, entity, instance.pk)
        base_revision = change.get("base_revision")
        if base_revision is None or revision > base_revision:
            return {
                "status": "CONFLICT",
                "entity_id": str(instance.pk),
                "detail": {
                    "message": "La version distante est plus récente que la version locale.",
                    "server_revision": revision,
                    "client_base_revision": base_revision,
                },
            }
    elif operation == "update":
        return {
            "status": "CONFLICT",
            "entity_id": None,
            "detail": {"message": "Une modification doit référencer server_id et base_revision."},
        }

    try:
        with transaction.atomic():
            payload = dict(change["payload"])
            validate_school_fks(school_id, entity, payload)
            if entity == "student":
                payload["school"] = school_id
                payload.pop("role", None)
                payload.pop("created_by", None)
            elif entity == "transaction":
                payload["school"] = school_id
                payload["type"] = "STUDENT_PAYMENT"
                payload["created_by"] = user
                idem = payload.get("idempotency_key")
                if idem:
                    existing_tx = model.objects.filter(
                        school_id=school_id, idempotency_key=idem
                    ).first()
                    if existing_tx:
                        return {
                            "status": "APPLIED",
                            "entity_id": str(existing_tx.pk),
                            "detail": {"duplicate": True, "message": "Transaction déjà reçue."},
                        }

            serializer_class = ENTITY_SERIALIZERS[entity]
            serializer = serializer_class(
                instance, data=payload, partial=instance is not None
            )
            serializer.is_valid(raise_exception=True)
            if entity == "transaction":
                obj = serializer.save(
                    created_by=user,
                    number=model.allocate_number(
                        serializer.validated_data["cash_box"],
                        model.Type.STUDENT_PAYMENT,
                    ),
                    status=model.Status.PENDING_APPROVAL,
                )
            else:
                obj = serializer.save()
            SyncAppliedUuid.objects.create(
                school_id=school_id,
                client_uuid=client_uuid,
                entity=entity,
                entity_id=str(obj.pk),
            )
        return {
            "status": "APPLIED",
            "entity_id": str(obj.pk),
            "detail": {"message": "Appliqué."},
        }
    except (
        serializers.ValidationError,
        DjangoValidationError,
        IntegrityError,
        ValueError,
    ) as exc:
        logger.warning("Sync rejected %s/%s: %s", entity, client_uuid, exc)
        return {
            "status": "REJECTED",
            "entity_id": str(instance.pk) if instance else None,
            "detail": {"message": str(exc)[:500]},
        }
