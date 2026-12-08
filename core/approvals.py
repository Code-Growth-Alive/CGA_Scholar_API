"""Workflow d'approbation des opérations sensibles.

Un utilisateur sans la permission ``approvals.decide`` qui modifie ou supprime
un enregistrement sensible (ou demande une extourne / une remise) crée une
``ApprovalRequest`` au lieu d'exécuter l'opération. Le promoteur l'approuve
(l'opération est alors exécutée) ou la rejette.
"""

from django.apps import apps
from django.db import IntegrityError, transaction
from django.db.models.deletion import ProtectedError
from django.forms.models import model_to_dict
from django.utils import timezone
from rest_framework import serializers, status
from rest_framework.response import Response

from .models import ApprovalRequest, AuditLog
from .notifications import send_notification
from .rbac import has_permission

APPROVAL_PERMISSION = "approvals.decide"

# entity ("app_label.Model") -> serializer utilisé pour appliquer une modification
_UPDATE_SERIALIZERS = {}
# (entity, action) -> fonction(instance, payload, actor) -> dict résultat
_EXECUTORS = {}


def entity_label(model_or_instance):
    meta = model_or_instance._meta
    return f"{meta.app_label}.{meta.object_name}"


def register_executor(entity, action, func):
    _EXECUTORS[(entity, action)] = func


def _jsonable(value):
    from .views import _jsonable as base

    return base(value)


def _payload_from_request(request):
    data = request.data
    if hasattr(data, "lists"):
        result = {}
        for key, values in data.lists():
            if any(hasattr(value, "read") for value in values):
                continue
            result[key] = values if len(values) > 1 else values[0]
        return result
    return _jsonable(dict(data))


def approval_required(request, school):
    """Vrai si l'opération sensible doit passer par une demande d'approbation."""
    if has_permission(request, APPROVAL_PERMISSION):
        return False
    from saas.models import SchoolSettings

    settings_row = SchoolSettings.objects.filter(school=school).first()
    if settings_row is None:
        return True
    return settings_row.sensitive_actions_require_approval


# Actions pour lesquelles une seule demande peut être en attente par objet
# (contrainte unique_pending_approval_per_entity_action).
SINGLE_PENDING_ACTIONS = (ApprovalRequest.Action.REVERSE, ApprovalRequest.Action.DELETE)


def pending_request_for(instance, action):
    """Demande en attente pour cet objet et cette action (ou None)."""
    return ApprovalRequest.objects.filter(
        entity=entity_label(instance),
        entity_id=str(instance.pk),
        action=action,
        status=ApprovalRequest.Status.PENDING,
    ).first()


def create_request(request, *, school, action, instance, payload=None, reason=""):
    """Crée la demande d'approbation.

    Pour une extourne ou une suppression déjà demandée, renvoie la demande
    en attente marquée ``already_pending`` (aucun doublon, aucun nouvel
    e-mail) ; ``pending_response`` répond alors 409.
    """
    if action in SINGLE_PENDING_ACTIONS:
        existing = pending_request_for(instance, action)
        if existing is not None:
            existing.already_pending = True
            return existing
    try:
        with transaction.atomic():
            approval = ApprovalRequest.objects.create(
                school=school,
                action=action,
                entity=entity_label(instance),
                entity_id=str(instance.pk),
                entity_repr=str(instance)[:255],
                payload=_jsonable(payload or {}),
                reason=(reason or "")[:255],
                requested_by=request.user,
            )
    except IntegrityError:  # demande simultanée : l'autre a gagné
        existing = pending_request_for(instance, action)
        if existing is None:
            raise
        existing.already_pending = True
        return existing
    AuditLog.objects.create(
        user=request.user,
        school=school,
        action="approval_requested",
        entity=approval.entity,
        entity_id=approval.entity_id,
        entity_repr=approval.entity_repr,
        after={"approval": approval.pk, "action": action, "payload": approval.payload},
        ip=request.META.get("REMOTE_ADDR"),
    )
    send_notification(
        "approval_requested",
        school=school,
        include_admins=False,
        message=(
            f"{request.user.get_full_name() or request.user.username} demande : "
            f"{approval.get_action_display().lower()} de « {approval.entity_repr} »."
            + (f" Motif : {reason}" if reason else "")
        ),
    )
    return approval


def pending_response(approval):
    from .serializers import ApprovalRequestSerializer

    if getattr(approval, "already_pending", False):
        return Response(
            {
                "detail": (
                    f"Une demande ({approval.get_action_display().lower()}) est déjà en "
                    "attente de validation par le promoteur pour cet enregistrement."
                ),
                "approval_request": ApprovalRequestSerializer(approval).data,
            },
            status=status.HTTP_409_CONFLICT,
        )
    return Response(
        {
            "detail": "Opération soumise à l'approbation du promoteur.",
            "approval_request": ApprovalRequestSerializer(approval).data,
        },
        status=status.HTTP_202_ACCEPTED,
    )


def _default_update(instance, payload, actor):
    serializer_class = _UPDATE_SERIALIZERS.get(entity_label(instance))
    if serializer_class is None:
        raise serializers.ValidationError("Aucune règle de modification pour cette entité.")
    serializer = serializer_class(instance, data=payload, partial=True)
    serializer.is_valid(raise_exception=True)
    before = model_to_dict(instance)
    updated = serializer.save()
    return {"before": _jsonable(before), "after": _jsonable(model_to_dict(updated))}


def _default_delete(instance, payload, actor):
    before = _jsonable(model_to_dict(instance))
    try:
        instance.delete()
    except ProtectedError:
        raise serializers.ValidationError(
            "Suppression impossible : l'enregistrement est utilisé par d'autres données."
        )
    return {"deleted": before}


def execute(approval, actor):
    """Exécute l'opération approuvée et renvoie le résultat sérialisable."""
    model = apps.get_model(approval.entity)
    instance = model.objects.filter(pk=approval.entity_id).first()
    if instance is None:
        raise serializers.ValidationError("L'enregistrement concerné n'existe plus.")
    func = _EXECUTORS.get((approval.entity, approval.action))
    if func is None:
        func = {
            ApprovalRequest.Action.UPDATE: _default_update,
            ApprovalRequest.Action.DELETE: _default_delete,
        }.get(approval.action)
    if func is None:
        raise serializers.ValidationError("Action d'approbation non prise en charge.")
    with transaction.atomic():
        return _jsonable(func(instance, approval.payload or {}, actor))


def decide(approval, actor, approve, note="", ip=None):
    if approval.status != ApprovalRequest.Status.PENDING:
        raise serializers.ValidationError("Cette demande a déjà été traitée.")
    approval.decided_by = actor
    approval.decided_at = timezone.now()
    approval.decision_note = (note or "")[:255]
    if approve:
        try:
            approval.result = execute(approval, actor)
            approval.status = ApprovalRequest.Status.APPROVED
        except (serializers.ValidationError, ValueError) as exc:
            detail = getattr(exc, "detail", None) or str(exc)
            approval.status = ApprovalRequest.Status.FAILED
            approval.result = {"error": _jsonable(detail)}
        except Exception as exc:  # erreurs de validation du modèle (immutabilité, etc.)
            from django.core.exceptions import ValidationError as DjangoValidationError

            if not isinstance(exc, DjangoValidationError):
                raise
            approval.status = ApprovalRequest.Status.FAILED
            approval.result = {"error": exc.messages}
    else:
        approval.status = ApprovalRequest.Status.REJECTED
    approval.save()
    AuditLog.objects.create(
        user=actor,
        school=approval.school,
        action=f"approval_{approval.status.lower()}",
        entity=approval.entity,
        entity_id=approval.entity_id,
        entity_repr=approval.entity_repr,
        after={
            "approval": approval.pk,
            "action": approval.get_action_display(),
            "result": approval.result,
        },
        ip=ip,
    )
    if approval.requested_by:
        send_notification(
            "approval_decided",
            user=approval.requested_by,
            school=approval.school,
            include_school=False,
            include_admins=False,
            message=(
                f"Votre demande ({approval.get_action_display().lower()} de "
                f"« {approval.entity_repr} ») est : {approval.get_status_display().lower()}."
                + (f" Note : {note}" if note else "")
            ),
        )
    return approval


class ApprovalRequiredMixin:
    """Soumet les modifications/suppressions à l'approbation du promoteur.

    ``approval_actions`` liste les actions DRF concernées. Les utilisateurs
    ayant ``approvals.decide`` (promoteur, administrateur) agissent directement.
    """

    approval_actions = ("update", "partial_update", "destroy")

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)
        serializer_class = getattr(cls, "serializer_class", None)
        if serializer_class is not None and hasattr(serializer_class, "Meta"):
            _UPDATE_SERIALIZERS.setdefault(
                entity_label(serializer_class.Meta.model), serializer_class
            )

    def _approval_school(self, instance):
        school = getattr(instance, "school", None)
        if school is not None:
            return school
        related = instance
        for part in getattr(self, "school_lookup", "school").split("__"):
            related = getattr(related, part, None)
            if related is None:
                return None
        return related

    def _needs_approval(self, instance):
        if self.action not in self.approval_actions:
            return False
        school = self._approval_school(instance)
        return school is not None and approval_required(self.request, school)

    def update(self, request, *args, **kwargs):
        instance = self.get_object()
        if not self._needs_approval(instance):
            return super().update(request, *args, **kwargs)
        partial = kwargs.get("partial", False)
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        if hasattr(self, "_validate_tenant_payload"):
            self._validate_tenant_payload(serializer, creating=False)
        approval = create_request(
            request,
            school=self._approval_school(instance),
            action=ApprovalRequest.Action.UPDATE,
            instance=instance,
            payload=_payload_from_request(request),
            reason=request.data.get("approval_reason", "") if hasattr(request.data, "get") else "",
        )
        return pending_response(approval)

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        if not self._needs_approval(instance):
            return super().destroy(request, *args, **kwargs)
        reason = request.query_params.get("reason") or (
            request.data.get("reason", "") if hasattr(request.data, "get") else ""
        )
        approval = create_request(
            request,
            school=self._approval_school(instance),
            action=ApprovalRequest.Action.DELETE,
            instance=instance,
            reason=reason,
        )
        return pending_response(approval)
