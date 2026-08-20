from django.contrib.auth import get_user_model
from django.core.exceptions import PermissionDenied
from rest_framework.permissions import BasePermission

User = get_user_model()


# ---------------------------------------------------------------------------
# Fonctions utilitaires
# ---------------------------------------------------------------------------

def get_user_role(user):
    return getattr(user, "role", None)


def is_promoteur(user):
    return user.is_authenticated and user.role == User.Role.PROMOTEUR


def is_directeur_or_above(user):
    return user.is_authenticated and user.role in (
        User.Role.PROMOTEUR,
        User.Role.DIRECTEUR,
    )


def is_proviseur_or_above(user):
    return user.is_authenticated and user.role in (
        User.Role.PROMOTEUR,
        User.Role.DIRECTEUR,
        User.Role.PROVISEUR,
    )


def is_caissier(user):
    return user.is_authenticated and user.role in (
        User.Role.CAISSIER_PRIMAIRE,
        User.Role.CAISSIER_SECONDAIRE,
    )


def require_role(user, *allowed_roles):
    if not user.is_authenticated:
        raise PermissionDenied("Authentification requise.")
    if user.role not in allowed_roles:
        raise PermissionDenied("Vous n'avez pas la permission d'effectuer cette action.")
    return True


# ---------------------------------------------------------------------------
# DRF Permission classes
# ---------------------------------------------------------------------------

class IsPromoteur(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role == User.Role.PROMOTEUR


class IsDirecteurOrAbove(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in (
            User.Role.PROMOTEUR,
            User.Role.DIRECTEUR,
        )


class IsProviseurOrAbove(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in (
            User.Role.PROMOTEUR,
            User.Role.DIRECTEUR,
            User.Role.PROVISEUR,
        )


class IsCaissier(BasePermission):
    def has_permission(self, request, view):
        return request.user and request.user.is_authenticated and request.user.role in (
            User.Role.CAISSIER_PRIMAIRE,
            User.Role.CAISSIER_SECONDAIRE,
        )


class IsCaissierOfCashRegister(BasePermission):
    def has_object_permission(self, request, view, obj):
        user = request.user
        if user.role in (User.Role.PROMOTEUR, User.Role.DIRECTEUR):
            return True
        if user.role.startswith("caissier"):
            cash_register = getattr(obj, "cash_register", None)
            return cash_register is not None and cash_register.cashier == user
        return False
