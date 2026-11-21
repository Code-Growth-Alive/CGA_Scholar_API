from rest_framework.permissions import BasePermission

from .tenancy import is_school_owner


class IsSuperAdmin(BasePermission):
    """Réservé au super administrateur de la plateforme (CGA_ADMIN ou superuser)."""

    message = "Accès réservé au super administrateur."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return bool(user.is_superuser or getattr(user, "role", None) == "cga_admin")


class IsSchoolOwner(BasePermission):
    """Réservé au proviseur propriétaire de l'établissement (ou au super admin)."""

    message = "Accès réservé au proviseur de cet établissement."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        school_id = view.kwargs.get("school_pk")
        if school_id is None:
            return False
        try:
            school_id = int(school_id)
        except (TypeError, ValueError):
            return False
        return is_school_owner(user, school_id)
