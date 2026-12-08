from django.apps import apps
from django.db.models import Q
from django.forms.models import model_to_dict
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from .models import ApprovalRequest, AuditLog
from .rbac import (
    has_permission,
    request_permissions,
    scoped_direction_id,
)
from .serializers import (
    ApprovalDecisionSerializer,
    ApprovalRequestSerializer,
    AuditLogSerializer,
)
from .tenancy import (
    accessible_school_ids,
    effective_role,
    is_platform_admin,
    resolve_active_school_id,
    resolve_school_year,
)

TENANT_FK_PATHS = {
    "school": lambda obj: obj.pk,
    "direction": lambda obj: getattr(obj, "school_id", None),
    "cash_box": lambda obj: getattr(obj, "school_id", None),
    "student": lambda obj: getattr(obj, "school_id", None),
    "fee_item": lambda obj: getattr(obj, "school_id", None),
    "category": lambda obj: getattr(obj, "school_id", None),
    "staff": lambda obj: getattr(obj, "school_id", None),
    "school_year": lambda obj: getattr(obj, "school_id", None),
    "school_class": lambda obj: getattr(obj, "direction", None)
    and obj.direction.school_id,
    "fee_scale": lambda obj: getattr(obj, "school_year", None)
    and obj.school_year.school_id,
    "payslip": lambda obj: getattr(obj, "school_id", None),
    "session": lambda obj: getattr(obj, "school_id", None),
    "line": lambda obj: getattr(obj, "session", None) and obj.session.school_id,
    "transaction": lambda obj: getattr(obj, "school_id", None),
}


def resolve_related_school(app_label, model_name, pk):
    model = apps.get_model(app_label, model_name)
    obj = model.objects.filter(pk=pk).first()
    if obj is None:
        return None
    if hasattr(obj, "school_id"):
        return obj.school_id
    field_names = {field.name for field in model._meta.concrete_fields}
    for key, getter in TENANT_FK_PATHS.items():
        if key in field_names:
            return getter(obj)
    return None


def _jsonable(value):
    if hasattr(value, "pk"):
        return value.pk
    if hasattr(value, "isoformat"):
        return value.isoformat()
    if hasattr(value, "_committed"):
        return value.name
    if isinstance(value, (str, int, float, bool)) or value is None:
        return value
    if isinstance(value, dict):
        return {key: _jsonable(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [_jsonable(item) for item in value]
    return str(value)


# Relations suivies pour retrouver l'établissement d'un objet audité.
_AUDIT_SCHOOL_RELATIONS = (
    "direction", "school_class", "school_year", "fee_scale", "fee_item", "student",
    "cash_box", "payslip", "session", "line", "rule", "staff", "source",
)


def audit_school(instance, depth=3):
    """Établissement d'un objet (lui-même pour une école), ou None."""
    if instance is None or depth < 0:
        return None
    if instance._meta.label == "saas.School":
        return instance
    if hasattr(instance, "school_id"):
        return getattr(instance, "school", None) if instance.school_id else None
    for relation in _AUDIT_SCHOOL_RELATIONS:
        try:
            related = getattr(instance, relation, None)
        except Exception:  # relation absente ou objet supprimé
            related = None
        if related is not None and hasattr(related, "_meta"):
            school = audit_school(related, depth - 1)
            if school is not None:
                return school
    return None


def _repr(instance):
    try:
        return str(instance)[:255]
    except Exception:
        return ""


def record_audit(
    *, user, action, instance=None, school=None, entity=None, entity_id=None,
    before=None, after=None, ip=None, entity_repr=None,
):
    """Écrit une entrée du journal d'audit (lisible : libellé de l'objet inclus)."""
    if instance is not None:
        entity = entity or instance.__class__.__name__
        entity_id = entity_id if entity_id is not None else instance.pk
        entity_repr = entity_repr if entity_repr is not None else _repr(instance)
        if school is None:
            school = audit_school(instance)
    return AuditLog.objects.create(
        user=user if user is not None and getattr(user, "is_authenticated", False) else None,
        school=school,
        action=action,
        entity=entity or "",
        entity_id=str(entity_id if entity_id is not None else ""),
        entity_repr=(entity_repr or "")[:255],
        before=_jsonable(before),
        after=_jsonable(after),
        ip=ip,
    )


class AuditMixin:
    """Journalise création, modification et suppression (avant / après)."""

    def _audit_school(self, instance):
        return audit_school(instance)

    def _audit(self, action, instance, before=None):
        request = self.request
        return record_audit(
            user=request.user,
            action=action,
            instance=instance,
            school=self._audit_school(instance),
            before=before,
            after=model_to_dict(instance),
            ip=request.META.get("REMOTE_ADDR"),
        )

    def perform_create(self, serializer):
        field_names = {field.name for field in serializer.Meta.model._meta.fields}
        if "created_by" in field_names:
            instance = serializer.save(created_by=self.request.user)
        else:
            instance = serializer.save()
        self._audit("create", instance)
        return instance

    def perform_update(self, serializer):
        before = model_to_dict(serializer.instance)
        updated = serializer.save()
        self._audit("update", updated, before=before)
        return updated

    def perform_destroy(self, instance):
        before = model_to_dict(instance)
        self._audit("delete", instance, before=before)
        instance.delete()


class CreatedByMixin(AuditMixin):
    """Renseigne created_by avec l'utilisateur de la requête à la création
    (et journalise les écritures, voir ``AuditMixin``)."""

    def get_permissions(self):
        return [*super().get_permissions(), RolePermission()]


def required_permissions(view, request):
    """Permissions exigées par la vue pour cette requête (au moins une suffit).

    Ordre de résolution : ``action_permissions[action]`` puis
    ``permission_scope`` (``<scope>.view`` en lecture, ``<scope>.manage`` en
    écriture) puis ``required_permissions`` (vues APIView).
    """
    action_name = getattr(view, "action", None)
    action_map = getattr(view, "action_permissions", None) or {}
    if action_name in action_map:
        required = action_map[action_name]
    else:
        scope = getattr(view, "permission_scope", None)
        if scope:
            suffix = "view" if request.method in permissions.SAFE_METHODS else "manage"
            required = f"{scope}.{suffix}"
        else:
            required = getattr(view, "required_permissions", None)
    if required is None:
        return None
    if isinstance(required, str):
        return (required,)
    return tuple(required)


class RolePermission(permissions.BasePermission):
    """Vérifie les permissions du rôle effectif dans l'établissement actif.

    Les vues déclarent ``permission_scope`` / ``action_permissions`` /
    ``required_permissions``. ``allowed_roles`` reste accepté pour les vues
    qui n'ont pas encore de permission déclarée.
    """

    message = "Votre rôle ne permet pas cette opération."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if is_platform_admin(request.user):
            return True
        required = required_permissions(view, request)
        if required is not None:
            granted = request_permissions(request)
            if not any(code in granted for code in required):
                raise PermissionDenied(self.message)
            return True
        allowed_roles = getattr(view, "allowed_roles", None)
        if not allowed_roles:
            return True
        role = effective_role(request.user, resolve_active_school_id(request))
        if role not in allowed_roles:
            raise PermissionDenied(self.message)
        return True


class RoleAssignmentGuard:
    def perform_create(self, serializer):
        self._guard_role(serializer)
        super().perform_create(serializer)

    def perform_update(self, serializer):
        self._guard_role(serializer)
        super().perform_update(serializer)

    def _guard_role(self, serializer):
        if "role" in getattr(serializer, "validated_data", {}) and not is_platform_admin(
            self.request.user
        ):
            raise PermissionDenied("L'attribution d'un rôle est réservée à l'administrateur.")


# Résolution de la direction d'un objet lié, pour le périmètre « direction ».
DIRECTION_FK_PATHS = {
    "direction": lambda obj: obj.pk,
    "school_class": lambda obj: obj.direction_id,
    "cash_box": lambda obj: obj.direction_id,
    "session": lambda obj: obj.direction_id,
    "line": lambda obj: obj.session.direction_id,
}


class SchoolScopedViewSetMixin:
    """Restreint les querysets aux établissements accessibles par l'utilisateur.

    Périmètres complémentaires :

    * ``direction_lookup`` : chemin vers la direction ; appliqué lorsque
      l'affiliation de l'utilisateur est limitée à une direction (Directeur).
      ``direction_nullable`` inclut les objets communes à toutes les directions.
    * ``school_year_lookup`` / ``school_year_date_field`` : filtrage des listes
      par l'année scolaire choisie (``?school_year=``, en-tête
      ``X-School-Year-ID`` ou année active de la session).
    """

    school_lookup = "school"
    direction_lookup = None
    direction_nullable = False
    school_year_lookup = None
    school_year_date_field = None
    school_year_explicit_only = False

    def get_permissions(self):
        return [*super().get_permissions(), RolePermission()]

    def _accessible_school_ids(self):
        return accessible_school_ids(self.request.user)

    def _scope_direction(self, queryset):
        if not self.direction_lookup:
            return queryset
        direction_id = scoped_direction_id(self.request)
        if direction_id is None:
            return queryset
        condition = Q(**{self.direction_lookup: direction_id})
        if self.direction_nullable:
            condition |= Q(**{f"{self.direction_lookup}__isnull": True})
        return queryset.filter(condition).distinct()

    def selected_school_year(self):
        if not hasattr(self, "_selected_school_year"):
            self._selected_school_year = resolve_school_year(
                self.request, explicit_only=self.school_year_explicit_only
            )
        return self._selected_school_year

    def _scope_school_year(self, queryset):
        if getattr(self, "action", None) != "list":
            return queryset
        if not (self.school_year_lookup or self.school_year_date_field):
            return queryset
        year = self.selected_school_year()
        if year is None:
            return queryset
        if self.school_year_lookup:
            return queryset.filter(**{self.school_year_lookup: year}).distinct()
        return queryset.filter(
            **{f"{self.school_year_date_field}__range": (year.start_date, year.end_date)}
        )

    def get_queryset(self):
        queryset = super().get_queryset()
        school_ids = self._accessible_school_ids()
        if school_ids is not None:
            if not school_ids:
                return queryset.none()
            queryset = queryset.filter(**{f"{self.school_lookup}__in": school_ids})
        queryset = self._scope_direction(queryset)
        return self._scope_school_year(queryset)

    def _validate_direction_scope(self, serializer):
        direction_id = scoped_direction_id(self.request)
        if direction_id is None:
            return
        for field, value in getattr(serializer, "validated_data", {}).items():
            resolver = DIRECTION_FK_PATHS.get(field)
            if resolver is None or value is None:
                continue
            related = resolver(value)
            if related is not None and related != direction_id:
                raise PermissionDenied("Cette opération sort du périmètre de votre direction.")

    def _target_school_id(self, serializer, creating):
        model = serializer.Meta.model
        data = getattr(serializer, "validated_data", {})
        if hasattr(model, "school"):
            school = data.get("school")
            if school is not None:
                return getattr(school, "pk", school)
            if not creating and serializer.instance is not None:
                return getattr(serializer.instance, "school_id", None)
            school_ids = self._accessible_school_ids()
            if school_ids is not None and len(school_ids) == 1:
                data["school"] = next(iter(school_ids))
                return next(iter(school_ids))
            active_school_id = resolve_active_school_id(self.request)
            if active_school_id is not None:
                data["school"] = active_school_id
            return active_school_id
        path = self.school_lookup.split("__")
        if creating:
            related = data.get(path[0])
            remainder = path[1:]
        else:
            related = serializer.instance
            remainder = path
        if related is None:
            return None
        for part in remainder:
            related = getattr(related, part, None)
            if related is None:
                return None
        return getattr(related, "school_id", None) or getattr(related, "pk", None)

    def _validate_tenant_payload(self, serializer, creating):
        request = self.request
        if getattr(request, "method", "GET") not in ("POST", "PUT", "PATCH"):
            return
        school_id = self._target_school_id(serializer, creating)
        school_ids = self._accessible_school_ids()
        if school_ids is not None:
            if school_id is None or school_id not in school_ids:
                raise PermissionDenied("Établissement non autorisé.")
        elif school_id is None:
            raise serializers.ValidationError(
                {"school": "L'établissement est obligatoire."}
            )
        for field, value in getattr(serializer, "validated_data", {}).items():
            resolver = TENANT_FK_PATHS.get(field)
            if resolver is None or value is None or field == "school":
                continue
            related_school_id = resolver(value)
            if related_school_id and related_school_id != school_id:
                raise PermissionDenied(
                    f"Le champ {field} appartient à un autre établissement."
                )
        self._validate_direction_scope(serializer)

    def create(self, request, *args, **kwargs):
        data = request.data
        model = self.get_serializer_class().Meta.model
        if hasattr(model, "school") and "school" not in data:
            active_school_id = resolve_active_school_id(request)
            if active_school_id is not None:
                data = data.copy()
                data["school"] = active_school_id

        serializer = self.get_serializer(data=data)
        serializer.is_valid(raise_exception=True)
        self._validate_tenant_payload(serializer, creating=True)
        self.perform_create(serializer)
        headers = self.get_success_headers(serializer.data)
        return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

    def update(self, request, *args, **kwargs):
        partial = kwargs.pop("partial", False)
        instance = self.get_object()
        serializer = self.get_serializer(instance, data=request.data, partial=partial)
        serializer.is_valid(raise_exception=True)
        self._validate_tenant_payload(serializer, creating=False)
        self.perform_update(serializer)
        return Response(serializer.data)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Piste d'audit immuable, en lecture seule."""

    queryset = AuditLog.objects.select_related("user", "school")
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["action", "entity", "entity_id", "user"]
    ordering_fields = ["timestamp"]
    ordering = ["-timestamp"]
    required_permissions = "audit.view"

    def get_queryset(self):
        user = self.request.user
        if is_platform_admin(user):
            return self.queryset
        school_ids = accessible_school_ids(user)
        if school_ids is None:
            return self.queryset
        return self.queryset.filter(school_id__in=school_ids)

    def get_permissions(self):
        return [permissions.IsAuthenticated(), RolePermission()]


class ApprovalRequestViewSet(viewsets.ReadOnlyModelViewSet):
    """Demandes d'approbation : le promoteur les tranche, le demandeur les suit.

    GET /approval-requests/?status=PENDING
    POST /approval-requests/{id}/approve/ | reject/ | cancel/
    """

    serializer_class = ApprovalRequestSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["status", "action", "entity", "entity_id", "requested_by"]
    ordering = ["-requested_at"]
    action_permissions = {"approve": "approvals.decide", "reject": "approvals.decide"}

    def get_permissions(self):
        return [permissions.IsAuthenticated(), RolePermission()]

    def get_queryset(self):
        queryset = ApprovalRequest.objects.select_related(
            "school", "requested_by", "decided_by"
        )
        if getattr(self, "swagger_fake_view", False):  # génération du schéma OpenAPI
            return queryset.none()
        user = self.request.user
        if is_platform_admin(user):
            return queryset
        school_ids = accessible_school_ids(user) or set()
        queryset = queryset.filter(school_id__in=school_ids)
        if has_permission(self.request, "approvals.decide"):
            active = resolve_active_school_id(self.request)
            return queryset.filter(school_id=active) if active else queryset
        return queryset.filter(requested_by=user)

    def _decide(self, request, approve):
        from .approvals import decide

        approval = self.get_object()
        serializer = ApprovalDecisionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        if not is_platform_admin(request.user) and effective_role(
            request.user, approval.school_id
        ) is None:
            raise PermissionDenied("Établissement non autorisé.")
        decide(
            approval,
            request.user,
            approve=approve,
            note=serializer.validated_data.get("note", ""),
            ip=request.META.get("REMOTE_ADDR"),
        )
        return Response(ApprovalRequestSerializer(approval).data)

    @extend_schema(request=ApprovalDecisionSerializer, responses=ApprovalRequestSerializer)
    @action(detail=True, methods=["post"])
    def approve(self, request, pk=None):
        return self._decide(request, approve=True)

    @extend_schema(request=ApprovalDecisionSerializer, responses=ApprovalRequestSerializer)
    @action(detail=True, methods=["post"])
    def reject(self, request, pk=None):
        return self._decide(request, approve=False)

    @extend_schema(request=None, responses=ApprovalRequestSerializer)
    @action(detail=True, methods=["post"])
    def cancel(self, request, pk=None):
        approval = self.get_object()
        if approval.requested_by_id != request.user.id:
            raise PermissionDenied("Seul le demandeur peut annuler sa demande.")
        if approval.status != ApprovalRequest.Status.PENDING:
            return Response(
                {"detail": "Cette demande a déjà été traitée."},
                status=status.HTTP_409_CONFLICT,
            )
        approval.status = ApprovalRequest.Status.CANCELLED
        approval.save(update_fields=["status"])
        return Response(ApprovalRequestSerializer(approval).data)
