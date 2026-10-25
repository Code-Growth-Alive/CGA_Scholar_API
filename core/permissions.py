from rest_framework.permissions import BasePermission


class IsSuperAdmin(BasePermission):
    """Réservé au super administrateur de la plateforme (CGA_ADMIN ou superuser)."""

    message = "Accès réservé au super administrateur."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        return bool(user.is_superuser or getattr(user, "role", None) == "cga_admin")
