from rest_framework.permissions import BasePermission

from core.permissions import IsSuperAdmin

from .tenancy import user_can_access_school


class IsSchoolAdmin(BasePermission):
    """Administrateur de l'école (directeur/promoteur) ou super administrateur."""

    message = "Accès réservé aux administrateurs de l'école."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if IsSuperAdmin().has_permission(request, view):
            return True
        return getattr(user, "role", None) in {"director", "promoter"}

    def has_object_permission(self, request, view, obj):
        return self.has_permission(request, view) and self._same_school(request.user, obj)

    @staticmethod
    def _same_school(user, obj):
        if user.is_superuser or getattr(user, "role", None) == "cga_admin":
            return True
        return user_can_access_school(user, getattr(obj, "school_id", None))
