from django.apps import apps
from django.forms.models import model_to_dict
from rest_framework import permissions, serializers, status, viewsets
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response

from .models import AuditLog
from .serializers import AuditLogSerializer
from .tenancy import (
    accessible_school_ids,
    effective_role,
    is_platform_admin,
    resolve_active_school_id,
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


class CreatedByMixin:
    """Renseigne created_by avec l'utilisateur de la requête à la création."""

    def get_permissions(self):
        return [*super().get_permissions(), RolePermission()]

    def _audit_school(self, instance):
        if hasattr(instance, "school_id"):
            return getattr(instance, "school", None)
        for relation in ("student", "school_class", "school_year", "cash_box", "payslip"):
            related = getattr(instance, relation, None)
            if related is not None and hasattr(related, "school"):
                return related.school
        return None

    def _audit(self, action, instance, before=None):
        request = self.request
        AuditLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            school=self._audit_school(instance),
            action=action,
            entity=instance.__class__.__name__,
            entity_id=str(instance.pk),
            before=_jsonable(before),
            after=_jsonable(model_to_dict(instance)),
            ip=request.META.get("REMOTE_ADDR"),
        )

    def perform_create(self, serializer):
        field_names = {field.name for field in serializer.Meta.model._meta.fields}
        if "created_by" in field_names:
            instance = serializer.save(created_by=self.request.user)
        else:
            instance = serializer.save()
        self._audit("create", instance)

    def perform_update(self, serializer):
        instance = self.get_object()
        before = model_to_dict(instance)
        updated = serializer.save()
        self._audit("update", updated, before=before)

    def perform_destroy(self, instance):
        before = model_to_dict(instance)
        self._audit("delete", instance, before=before)
        instance.delete()


class RolePermission(permissions.BasePermission):
    """Applique les rôles déclarés par chaque endpoint avant validation."""

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        allowed_roles = getattr(view, "allowed_roles", None)
        if not allowed_roles:
            return True
        role = effective_role(request.user, resolve_active_school_id(request))
        if role == "cga_admin":
            return True
        if role not in allowed_roles:
            raise PermissionDenied("Votre rôle ne permet pas cette opération.")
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


class CashierReadOnly(permissions.BasePermission):
    message = "Cette opération est réservée à la direction et à la comptabilité."

    def has_permission(self, request, view):
        role = effective_role(request.user, resolve_active_school_id(request))
        if role != "cashier":
            return True
        return request.method in permissions.SAFE_METHODS


class SchoolScopedViewSetMixin:
    """Restreint les querysets aux établissements accessibles par l'utilisateur."""

    school_lookup = "school"

    def get_permissions(self):
        return [*super().get_permissions(), RolePermission()]

    def _accessible_school_ids(self):
        return accessible_school_ids(self.request.user)

    def get_queryset(self):
        queryset = super().get_queryset()
        school_ids = self._accessible_school_ids()
        if school_ids is None:
            return queryset
        if not school_ids:
            return queryset.none()
        return queryset.filter(**{f"{self.school_lookup}__in": school_ids})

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
    """Piste d'audit immuable. Lecture seule (contrôle admin/promoteur ajouté avec les permissions)."""

    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["action", "entity", "entity_id", "user"]
    ordering_fields = ["timestamp"]
    ordering = ["-timestamp"]
    allowed_roles = {"promoter", "director", "accountant"}

    def get_queryset(self):
        user = self.request.user
        if user.is_superuser or getattr(user, "role", None) == "cga_admin":
            return self.queryset
        school_ids = accessible_school_ids(user)
        if school_ids is None:
            return self.queryset
        return self.queryset.filter(school_id__in=school_ids)

    def get_permissions(self):
        return [permissions.IsAuthenticated(), RolePermission()]
