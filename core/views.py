from django.forms.models import model_to_dict
from rest_framework import permissions, viewsets
from rest_framework.exceptions import PermissionDenied

from .models import AuditLog
from .serializers import AuditLogSerializer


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
        if request.user.is_superuser or request.user.role == "cga_admin":
            return True
        if request.user.role not in allowed_roles:
            raise PermissionDenied("Votre rôle ne permet pas cette opération.")
        return True


class SchoolScopedViewSetMixin:
    """Restreint les querysets aux établissements accessibles par l'utilisateur."""

    school_lookup = "school"

    def get_permissions(self):
        return [*super().get_permissions(), RolePermission()]

    def _accessible_school_ids(self):
        user = self.request.user
        if user.is_superuser or getattr(user, "role", None) == "cga_admin":
            return None
        ids = set()
        for relation in ("school", "staff", "student"):
            value = getattr(user, relation, None)
            school_id = getattr(value, "school_id", None) if relation != "school" else getattr(value, "pk", None)
            if school_id:
                ids.add(school_id)
        ids.update(
            user.school_memberships.values_list("school_id", flat=True)
            if hasattr(user, "school_memberships")
            else []
        )
        return ids

    def get_queryset(self):
        queryset = super().get_queryset()
        school_ids = self._accessible_school_ids()
        if school_ids is None or not school_ids:
            return queryset
        return queryset.filter(**{f"{self.school_lookup}__in": school_ids})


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
        school_ids = user.school_memberships.values_list(
            "school_id", flat=True
        ) if hasattr(user, "school_memberships") else []
        return self.queryset.filter(school_id__in=school_ids)

    def get_permissions(self):
        return [permissions.IsAuthenticated(), RolePermission()]
