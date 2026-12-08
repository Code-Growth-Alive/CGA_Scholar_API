from django.conf import settings
from django.contrib.auth import get_user_model
from django.db import transaction
from django.db.models import Q
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import generics, permissions, serializers, status, viewsets, views
from rest_framework.decorators import action
from rest_framework.exceptions import NotFound, PermissionDenied
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from core.notifications import send_notification
from core.permissions import IsSuperAdmin
from core.rbac import PERMISSION_GROUPS, has_permission, request_permissions, role_label
from core.tenancy import (
    clear_active_school,
    clear_active_school_year,
    effective_role,
    is_platform_admin,
    resolve_active_school_id,
    set_active_school,
    set_active_school_year,
)
from core.views import (
    AuditMixin,
    CreatedByMixin,
    RolePermission,
    SchoolScopedViewSetMixin,
    accessible_school_ids,
    record_audit,
)

from .models import (
    BILLING_CYCLE_MONTHS,
    OWNER_ROLES,
    Feature,
    Plan,
    RoleDefinition,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
    UserSchoolMembership,
    add_months,
)
from .serializers import (
    SchoolRoleSerializer,
    ActiveSchoolSerializer,
    AdminResetPasswordSerializer,
    RoleDefinitionSerializer,
    UserApproveSerializer,
    UserCreateSerializer,
    default_password,
    ChangePasswordSerializer,
    FeatureSerializer,
    ForgotPasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    MeSerializer,
    PlanSerializer,
    PublicPlanSerializer,
    PublicSchoolSerializer,
    RegisterSerializer,
    ResetPasswordSerializer,
    SchoolOwnerSerializer,
    SchoolOwnerUpdateSerializer,
    SchoolSerializer,
    SchoolSettingsSerializer,
    SchoolYearSerializer,
    SubscriptionSerializer,
    UserSchoolMembershipSerializer,
    UserSerializer,
    _validate_password,
)

User = get_user_model()


class PlatformWriteOnly(permissions.BasePermission):
    """Lecture pour tout utilisateur connecté ; écriture réservée à l'administrateur."""

    message = "Action réservée à l'administrateur."

    def has_permission(self, request, view):
        if not request.user or not request.user.is_authenticated:
            return False
        if request.method in permissions.SAFE_METHODS:
            return True
        return is_platform_admin(request.user)


class LoginView(generics.GenericAPIView):
    """POST /auth/login/ — JWT access + refresh (username ou e-mail)."""

    serializer_class = LoginSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "login"

    def post(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        return Response(serializer.validated_data)


class RegisterView(generics.CreateAPIView):
    """POST /auth/register/ — inscription libre (activation par un admin)."""

    serializer_class = RegisterSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "register"

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        detail = (
            "Compte créé. Vous pouvez vous connecter."
            if user.is_active
            else "Compte créé. Il sera activé par un administrateur."
        )
        send_notification(
            "registration",
            user=user,
            message=f"{detail} Votre identifiant de connexion est votre adresse e-mail.",
            include_school=False,
        )
        return Response(
            {"id": user.id, "username": user.username, "detail": detail},
            status=status.HTTP_201_CREATED,
        )


class RefreshView(TokenRefreshView):
    """POST /auth/refresh/ — renouvelle le jeton refresh."""


class VerifyView(TokenVerifyView):
    """POST /auth/verify/ — vérifie la validité d'un jeton."""


class LogoutView(generics.GenericAPIView):
    """POST /auth/logout/ — révoque (blackliste) le jeton refresh."""

    serializer_class = LogoutSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh = request.data.get("refresh")
        if refresh:
            try:
                RefreshToken(refresh).blacklist()
            except Exception:
                return Response(
                    {"detail": "Jeton refresh invalide."},
                    status=status.HTTP_400_BAD_REQUEST,
                )
        return Response({"detail": "Déconnexion effectuée."})


class ChangePasswordView(generics.GenericAPIView):
    """POST /auth/change-password/ — change le mot de passe connecté."""

    serializer_class = ChangePasswordSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        send_notification(
            "password_changed",
            user=user,
            message="Votre mot de passe a été modifié avec succès.",
            include_school=False,
        )
        return Response({"detail": "Mot de passe modifié."})


class ForgotPasswordView(generics.GenericAPIView):
    """POST /auth/forgot-password/ — envoie un lien/token de réinitialisation."""

    serializer_class = ForgotPasswordSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset"

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        payload = serializer.get_reset_payload()
        if payload and serializer.user.email:
            reset_url = f"{settings.FRONTEND_URL.rstrip('/')}/reset-password?uid={payload['uid']}&token={payload['token']}"
            send_notification(
                "password_reset",
                user=serializer.user,
                message="Utilisez le lien ci-dessous pour réinitialiser votre mot de passe.",
                action_url=reset_url,
                include_school=False,
                include_admins=False,
            )

        body = {
            "detail": "Si un compte correspond, un lien de réinitialisation a été envoyé."
        }
        if settings.DEBUG and payload:
            body.update(payload)
        return Response(body)


class ResetPasswordView(generics.GenericAPIView):
    """POST /auth/reset-password/ — réinitialise avec uid + token."""

    serializer_class = ResetPasswordSerializer
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "password_reset"

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        send_notification(
            "password_changed",
            user=user,
            message="Votre mot de passe a été réinitialisé avec succès.",
            include_school=False,
        )
        return Response({"detail": "Mot de passe réinitialisé."})


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /me/ — profil de l'utilisateur authentifié."""

    serializer_class = MeSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        return self.request.user


class ActiveSchoolView(generics.GenericAPIView):
    """POST /me/active-school/ — change l'établissement courant de la session."""

    serializer_class = ActiveSchoolSerializer
    permission_classes = [permissions.IsAuthenticated]

    def _me(self, request):
        return MeSerializer(request.user, context={"request": request}).data

    def _selectable_school(self, request, school_id):
        allowed_ids = accessible_school_ids(request.user)
        if allowed_ids is not None and school_id not in allowed_ids:
            raise PermissionDenied("Établissement non autorisé.")
        queryset = School.objects.filter(pk=school_id)
        if not is_platform_admin(request.user):
            queryset = queryset.filter(is_active=True)
        school = queryset.first()
        if school is None:
            raise PermissionDenied("Établissement introuvable ou inactif.")
        return school

    def post(self, request):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        school = self._selectable_school(request, serializer.validated_data["school"])
        set_active_school(request, school)
        return Response(
            {
                "detail": "Établissement courant mis à jour.",
                "active_school": {"id": school.id, "name": school.name},
                "user": self._me(request),
            }
        )

    def delete(self, request):
        clear_active_school(request)
        return Response(
            {"detail": "Établissement courant réinitialisé.", "user": self._me(request)}
        )


class ActiveSchoolYearView(generics.GenericAPIView):
    """POST/DELETE /me/active-school-year/ — année scolaire de travail de la session.

    L'année choisie filtre les listes (élèves inscrits, transactions, dettes,
    présences, notes…) sans modifier l'année active de l'établissement. Les
    caisses et les dossiers des élèves sont conservés d'une année à l'autre.
    """

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(
        request=inline_serializer(
            name="ActiveSchoolYearRequest",
            fields={"school_year": serializers.IntegerField()},
        ),
        responses=OpenApiTypes.OBJECT,
    )
    def post(self, request):
        raw = request.data.get("school_year")
        try:
            year_id = int(raw)
        except (TypeError, ValueError):
            return Response(
                {"school_year": ["Identifiant d'année scolaire invalide."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        queryset = SchoolYear.objects.filter(pk=year_id)
        allowed = accessible_school_ids(request.user)
        if allowed is not None:
            queryset = queryset.filter(school_id__in=allowed)
        year = queryset.first()
        if year is None:
            raise PermissionDenied("Année scolaire introuvable ou non autorisée.")
        set_active_school(request, year.school)
        set_active_school_year(request, year)
        return Response(
            {
                "detail": "Année scolaire de travail mise à jour.",
                "active_school_year": SchoolYearSerializer(year).data,
                "user": MeSerializer(request.user, context={"request": request}).data,
            }
        )

    @extend_schema(request=None, responses=OpenApiTypes.OBJECT)
    def delete(self, request):
        clear_active_school_year(request)
        return Response(
            {
                "detail": "Année scolaire de travail réinitialisée (année active).",
                "user": MeSerializer(request.user, context={"request": request}).data,
            }
        )


class SchoolMembershipPermission(permissions.BasePermission):
    """Lecture : ``users.view`` ; écriture : ``users.manage`` dans cet établissement."""

    message = "Action réservée à l'administrateur."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        if is_platform_admin(user):
            return True
        try:
            school_id = int(view.kwargs.get("school_pk"))
        except (TypeError, ValueError):
            return False
        allowed = accessible_school_ids(user) or set()
        if school_id not in allowed:
            return False
        request._cga_active_school_id = school_id
        request.active_school_id = school_id
        request.__dict__.pop("_cga_permissions", None)
        needed = "users.view" if request.method in permissions.SAFE_METHODS else "users.manage"
        return has_permission(request, needed)


class SchoolMembershipViewSet(viewsets.ModelViewSet):
    """Affiliations (accès) d'une école : rôle, direction et caisse de chaque compte."""

    serializer_class = UserSchoolMembershipSerializer
    permission_classes = [permissions.IsAuthenticated, SchoolMembershipPermission]
    http_method_names = ["get", "post", "patch", "delete", "head", "options"]

    def _school(self):
        school = School.objects.filter(pk=self.kwargs.get("school_pk")).first()
        if school is None:
            raise PermissionDenied("Établissement introuvable.")
        return school

    def get_queryset(self):
        return (
            UserSchoolMembership.objects.filter(school_id=self.kwargs.get("school_pk"))
            .select_related("user", "school", "direction", "cash_box")
            .order_by("user__username")
        )

    def _audit(self, action, instance, before=None):
        record_audit(
            user=self.request.user,
            action=action,
            instance=instance,
            entity="UserSchoolMembership",
            school=School.objects.filter(pk=self.kwargs.get("school_pk")).first(),
            entity_repr=f"Accès de {_user_label(instance.user)}",
            before=before,
            after={
                "utilisateur": _user_label(instance.user),
                "role": role_label(instance.role) or instance.role,
                "is_active": instance.is_active,
            },
            ip=self.request.META.get("REMOTE_ADDR"),
        )

    def _guard_target(self, target, instance=None):
        if is_platform_admin(target) and not is_platform_admin(self.request.user):
            raise PermissionDenied("Ce compte est administrateur plateforme.")
        if instance is not None and instance.user_id == self.request.user.id:
            if self.request.method == "DELETE":
                raise PermissionDenied("Vous ne pouvez pas révoquer votre propre accès.")
            if self.request.data.get("is_active") is False:
                raise PermissionDenied("Vous ne pouvez pas désactiver votre propre accès.")

    def perform_create(self, serializer):
        user = serializer.validated_data["user"]
        self._guard_target(user)
        instance = serializer.save(school=self._school())
        self._audit("create", instance)
        send_notification(
            "membership_created",
            user=instance.user,
            school=instance.school,
            message=(
                f"Un accès vous a été accordé sur {instance.school.name} "
                f"avec le rôle {instance.get_role_display() or 'utilisateur'}."
            ),
        )

    def perform_update(self, serializer):
        instance = serializer.instance
        self._guard_target(instance.user, instance)
        updated = serializer.save()
        self._audit("update", updated)
        send_notification(
            "membership_updated",
            user=updated.user,
            school=updated.school,
            message=(
                f"Votre accès à {updated.school.name} a été mis à jour : "
                f"rôle {updated.get_role_display() or 'utilisateur'}, "
                f"actif={updated.is_active}."
            ),
        )

    def perform_destroy(self, instance):
        self._guard_target(instance.user, instance)
        before = {
            "utilisateur": _user_label(instance.user),
            "role": role_label(instance.role) or instance.role,
            "is_active": instance.is_active,
        }
        self._audit("delete", instance, before=before)
        school = instance.school
        user = instance.user
        instance.delete()
        send_notification(
            "membership_deleted",
            user=user,
            school=school,
            message=f"Votre accès à {school.name} a été révoqué.",
        )


def _membership_extras(school, direction_id, cash_box_id):
    from academic.models import Direction
    from treasury.models import CashBox

    direction = None
    cash_box = None
    if direction_id:
        direction = Direction.objects.filter(pk=direction_id, school=school).first()
        if direction is None:
            raise serializers.ValidationError(
                {"direction": "Cette direction n'appartient pas à l'établissement."}
            )
    if cash_box_id:
        cash_box = CashBox.objects.filter(pk=cash_box_id, school=school).first()
        if cash_box is None:
            raise serializers.ValidationError(
                {"cash_box": "Cette caisse n'appartient pas à l'établissement."}
            )
    return direction, cash_box


def _attach_membership(user, school, role, direction_id=None, cash_box_id=None):
    direction, cash_box = _membership_extras(school, direction_id, cash_box_id)
    if role == User.Role.CASHIER and cash_box is None:
        raise serializers.ValidationError(
            {"cash_box": "Une caisse est obligatoire pour un caissier / percepteur."}
        )
    has_primary = user.school_memberships.filter(is_primary=True, is_active=True).exists()
    membership, _ = UserSchoolMembership.objects.update_or_create(
        user=user,
        school=school,
        defaults={
            "role": role,
            "direction": direction,
            "cash_box": cash_box,
            "is_active": True,
            "is_primary": not has_primary
            or user.school_memberships.filter(
                school=school, is_primary=True
            ).exists(),
        },
    )
    return membership


class UserViewSet(viewsets.ModelViewSet):
    """Comptes utilisateurs.

    Création, modification, désactivation et réinitialisation des mots de
    passe : permission ``users.manage`` (administrateur). Lecture :
    ``users.view`` (promoteur, proviseur…). Un compte créé sans mot de passe
    reçoit le mot de passe par défaut, à changer à la première connexion.
    """

    permission_scope = "users"
    action_permissions = {
        "pending": "users.manage",
        "approve": "users.manage",
        "activate": "users.manage",
        "deactivate": "users.manage",
        "reset_password": "users.manage",
    }
    queryset = User.objects.all().order_by("username")
    serializer_class = UserSerializer
    filterset_fields = ["role", "is_active"]
    search_fields = ["username", "first_name", "last_name", "email"]

    def get_permissions(self):
        return [permissions.IsAuthenticated(), RolePermission()]

    def get_serializer_class(self):
        if self.action == "create":
            return UserCreateSerializer
        return super().get_serializer_class()

    def get_queryset(self):
        queryset = super().get_queryset().prefetch_related("school_memberships")
        user = self.request.user
        if is_platform_admin(user):
            school = self.request.query_params.get("school")
            if school and school.isdigit():
                queryset = queryset.filter(school_memberships__school_id=int(school))
            return queryset.distinct()
        school_ids = accessible_school_ids(user)
        if not school_ids:
            return queryset.none()
        return queryset.filter(
            Q(school_memberships__school_id__in=school_ids,
              school_memberships__is_active=True)
            | Q(staff__school_id__in=school_ids)
            | Q(student__school_id__in=school_ids)
        ).distinct()

    def _guard_target(self, target):
        if is_platform_admin(target) and not is_platform_admin(self.request.user):
            raise PermissionDenied("Ce compte est administrateur plateforme.")

    def _target_school(self, requested):
        if is_platform_admin(self.request.user):
            return requested
        active_id = resolve_active_school_id(self.request)
        allowed = accessible_school_ids(self.request.user) or set()
        if requested is not None:
            if requested.pk not in allowed:
                raise PermissionDenied("Établissement non autorisé.")
            return requested
        if active_id is None:
            raise serializers.ValidationError(
                {"school": "L'établissement est obligatoire pour cette opération."}
            )
        return School.objects.get(pk=active_id)

    def _audit(self, action_name, user, before=None, school=None):
        if school is None:
            school_id = resolve_active_school_id(self.request)
            if school_id is None:
                membership = user.school_memberships.filter(is_active=True).order_by(
                    "-is_primary", "pk"
                ).first()
                school_id = membership.school_id if membership else None
            school = School.objects.filter(pk=school_id).first() if school_id else None
        record_audit(
            user=self.request.user,
            action=action_name,
            instance=user,
            entity="User",
            school=school,
            entity_repr=_user_label(user),
            before=before,
            after={"role": user.role, "is_active": user.is_active},
            ip=self.request.META.get("REMOTE_ADDR"),
        )

    @transaction.atomic
    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        school = self._target_school(serializer.validated_data.get("school"))
        direction_id = serializer.validated_data.get("direction")
        cash_box_id = serializer.validated_data.get("cash_box")
        user = serializer.save()
        if school is not None:
            _attach_membership(user, school, user.role, direction_id, cash_box_id)
        self._audit("create", user, school=school)
        initial_password = getattr(user, "initial_password", None)
        send_notification(
            "access_updated",
            user=user,
            school=school,
            include_school=False,
            message=(
                f"Votre compte a été créé avec le rôle {role_label(user.role) or 'utilisateur'}. "
                "Changez votre mot de passe à la première connexion."
            ),
        )
        data = UserSerializer(user, context={"request": request}).data
        data["initial_password"] = initial_password
        return Response(data, status=status.HTTP_201_CREATED)

    def perform_update(self, serializer):
        user = serializer.instance
        self._guard_target(user)
        if user.pk == self.request.user.pk and serializer.validated_data.get("is_active") is False:
            raise PermissionDenied("Vous ne pouvez pas désactiver votre propre compte.")
        previous_role = user.role
        previous_active = user.is_active
        serializer.save()
        self._audit("update", user, before={"role": previous_role, "is_active": previous_active})
        if previous_role != user.role or previous_active != user.is_active:
            primary = user.school_memberships.filter(
                is_active=True, is_primary=True
            ).select_related("school").first()
            send_notification(
                "access_updated",
                user=user,
                school=primary.school if primary else None,
                include_school=False,
                message=(
                    f"Votre rôle est désormais {role_label(user.role) or 'utilisateur'} "
                    f"et votre compte est {'actif' if user.is_active else 'inactif'}."
                ),
            )

    def perform_destroy(self, instance):
        self._guard_target(instance)
        if instance.pk == self.request.user.pk:
            raise PermissionDenied("Vous ne pouvez pas supprimer votre propre compte.")
        if not is_platform_admin(self.request.user):
            raise PermissionDenied(
                "La suppression d'un compte est réservée à l'administrateur ; désactivez-le."
            )
        self._audit("delete", instance)
        instance.delete()

    def _set_active(self, request, active):
        user = self.get_object()
        self._guard_target(user)
        if user.pk == request.user.pk and not active:
            raise PermissionDenied("Vous ne pouvez pas désactiver votre propre compte.")
        before = {"is_active": user.is_active}
        user.is_active = active
        user.save(update_fields=["is_active"])
        self._audit("activate" if active else "deactivate", user, before=before)
        send_notification(
            "access_updated",
            user=user,
            include_school=False,
            message=f"Votre compte est désormais {'actif' if active else 'désactivé'}.",
        )
        return Response(UserSerializer(user, context={"request": request}).data)

    @extend_schema(request=None, responses=UserSerializer)
    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        """POST /users/{id}/activate/ — réactive un compte."""
        return self._set_active(request, True)

    @extend_schema(request=None, responses=UserSerializer)
    @action(detail=True, methods=["post"])
    def deactivate(self, request, pk=None):
        """POST /users/{id}/deactivate/ — désactive un compte (sans le supprimer)."""
        return self._set_active(request, False)

    @extend_schema(responses=UserSerializer(many=True))
    @action(detail=False, methods=["get"])
    def pending(self, request):
        """GET /users/pending/ — comptes inscrits en attente d'activation."""
        queryset = User.objects.filter(is_active=False, last_login__isnull=True)
        if not is_platform_admin(request.user):
            queryset = queryset.filter(pk__in=self.get_queryset().values("pk"))
        queryset = queryset.order_by("-date_joined")
        page = self.paginate_queryset(queryset)
        if page is not None:
            return self.get_paginated_response(
                UserSerializer(page, many=True, context={"request": request}).data
            )
        return Response(UserSerializer(queryset, many=True, context={"request": request}).data)

    def _approval_target(self, pk):
        target = User.objects.filter(pk=pk).first()
        if target is None:
            from django.http import Http404

            raise Http404
        if not is_platform_admin(self.request.user) and not self.get_queryset().filter(
            pk=pk
        ).exists() and target.last_login is not None:
            from django.http import Http404

            raise Http404
        return target

    @extend_schema(request=UserApproveSerializer, responses=OpenApiTypes.OBJECT)
    @action(detail=True, methods=["post"])
    @transaction.atomic
    def approve(self, request, pk=None):
        """POST /users/{id}/approve/ — active un compte auto-inscrit et l'affecte."""
        user = self._approval_target(pk)
        self._guard_target(user)
        serializer = UserApproveSerializer(data=request.data, context={"request": request})
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if "role" in data:
            user.role = data["role"]
        school = data.get("school")
        if school is not None or not is_platform_admin(request.user):
            school = self._target_school(school)
        new_password = None
        if data.get("reset_password"):
            new_password = default_password()
            user.set_password(new_password)
            user.must_change_password = True
        user.is_active = True
        user.save()
        if school is not None:
            _attach_membership(
                user, school, user.role, data.get("direction"), data.get("cash_box")
            )
        self._audit("approve", user)
        send_notification(
            "account_approved",
            user=user,
            school=school,
            include_school=False,
            message=(
                f"Votre compte a été activé avec le rôle {role_label(user.role) or 'utilisateur'}."
                + (" Un mot de passe initial vous a été attribué : changez-le à la connexion." if new_password else "")
            ),
        )
        body = UserSerializer(user, context={"request": request}).data
        body["initial_password"] = new_password
        return Response(body)

    @extend_schema(request=AdminResetPasswordSerializer, responses=OpenApiTypes.OBJECT)
    @action(detail=True, methods=["post"], url_path="reset-password")
    def reset_password(self, request, pk=None):
        """POST /users/{id}/reset-password/ — réinitialisation par l'administrateur."""
        user = self.get_object()
        self._guard_target(user)
        serializer = AdminResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_password = serializer.validated_data.get("new_password") or default_password()
        if serializer.validated_data.get("new_password"):
            _validate_password(new_password, user)
        user.set_password(new_password)
        user.failed_attempts = 0
        user.locked_until = None
        user.must_change_password = True
        user.save(update_fields=[
            "password", "failed_attempts", "locked_until", "must_change_password",
        ])
        self._audit("reset_password", user)
        send_notification(
            "admin_password_reset",
            user=user,
            message=(
                "Un administrateur a réinitialisé votre mot de passe. "
                f"Votre nouveau mot de passe est : {new_password}. "
                "Vous devrez le changer à la prochaine connexion."
            ),
            include_school=False,
        )
        return Response(
            {
                "detail": "Mot de passe réinitialisé.",
                "username": user.username,
                "new_password": new_password,
                "must_change_password": True,
            }
        )


class RoleDefinitionViewSet(AuditMixin, viewsets.ModelViewSet):
    """GET/POST /roles/ — définitions globales des types d'utilisateurs.

    Lecture : tout utilisateur connecté. Écriture : administrateur de la
    plateforme. Les rôles système ne peuvent pas être supprimés. Pour adapter
    un rôle à un seul établissement : ``/schools/{id}/roles/``.
    """

    queryset = RoleDefinition.objects.filter(school__isnull=True)
    serializer_class = RoleDefinitionSerializer
    filterset_fields = ["is_system", "is_active"]
    search_fields = ["code", "name"]
    lookup_field = "code"
    action_permissions = {
        "create": "roles.manage",
        "update": "roles.manage",
        "partial_update": "roles.manage",
        "destroy": "roles.manage",
        "reset": "roles.manage",
    }

    def get_permissions(self):
        return [permissions.IsAuthenticated(), PlatformWriteOnly()]

    def get_queryset(self):
        queryset = super().get_queryset()
        if not is_platform_admin(self.request.user):
            queryset = queryset.exclude(code=User.Role.CGA_ADMIN)
        return queryset

    def perform_destroy(self, instance):
        if instance.is_system:
            raise PermissionDenied("Un rôle système ne peut pas être supprimé ; désactivez-le.")
        if User.objects.filter(role=instance.code).exists() or UserSchoolMembership.objects.filter(
            role=instance.code
        ).exists():
            raise serializers.ValidationError(
                {"detail": "Ce rôle est attribué à des utilisateurs : réaffectez-les d'abord."}
            )
        super().perform_destroy(instance)

    @extend_schema(request=None, responses=RoleDefinitionSerializer)
    @action(detail=True, methods=["post"])
    def reset(self, request, code=None):
        """POST /roles/{code}/reset/ — rétablit les permissions par défaut d'un rôle système."""
        from core.rbac import SYSTEM_ROLES

        role = self.get_object()
        spec = SYSTEM_ROLES.get(role.code)
        if spec is None:
            return Response(
                {"detail": "Seuls les rôles système ont des permissions par défaut."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        before = {"permissions": list(role.permissions or []), "is_active": role.is_active}
        role.permissions = sorted(spec["permissions"])
        role.is_active = True
        role.save(update_fields=["permissions", "is_active", "updated_at"])
        record_audit(
            user=request.user, action="role_reset", instance=role, entity="RoleDefinition",
            entity_id=role.code, before=before,
            after={"permissions": role.permissions, "is_active": True},
            ip=request.META.get("REMOTE_ADDR"),
        )
        return Response(RoleDefinitionSerializer(role).data)


class SchoolRolePermission(permissions.BasePermission):
    """Lecture : ``users.view`` ou ``roles.manage`` ; écriture : ``roles.manage``,
    évalués dans l'établissement de l'URL."""

    message = "Votre rôle ne permet pas de gérer les rôles de cet établissement."

    def has_permission(self, request, view):
        user = request.user
        if not user or not user.is_authenticated:
            return False
        try:
            school_id = int(view.kwargs.get("school_pk"))
        except (TypeError, ValueError):
            return False
        if not School.objects.filter(pk=school_id).exists():
            raise NotFound("Établissement introuvable.")
        if is_platform_admin(user):
            return True
        if school_id not in (accessible_school_ids(user) or set()):
            return False
        request._cga_active_school_id = school_id
        request.active_school_id = school_id
        request.__dict__.pop("_cga_permissions", None)
        if request.method in permissions.SAFE_METHODS:
            return has_permission(request, "users.view") or has_permission(request, "roles.manage")
        return has_permission(request, "roles.manage")


class SchoolRoleViewSet(viewsets.ViewSet):
    """Rôles et permissions d'un établissement : ``/schools/{school_pk}/roles/``.

    - ``GET`` : rôles applicables dans l'établissement (définition propre à
      l'établissement si elle existe, sinon définition globale).
    - ``PATCH /{code}/`` : adapte le rôle pour cet établissement seulement.
    - ``POST`` : crée un type d'utilisateur propre à l'établissement.
    - ``DELETE /{code}/`` ou ``POST /{code}/reset/`` : revient à la définition
      globale (ou supprime un rôle propre à l'établissement non attribué).

    Hors administrateur, on ne peut accorder que des permissions que l'on
    possède soi-même, ni retirer ``roles.manage`` de son propre rôle.
    """

    permission_classes = [permissions.IsAuthenticated, SchoolRolePermission]
    serializer_class = SchoolRoleSerializer
    lookup_field = "code"
    lookup_value_regex = r"[-a-zA-Z0-9_]+"

    # -- helpers ---------------------------------------------------------
    def _school_id(self):
        return int(self.kwargs["school_pk"])

    def _is_admin(self):
        return is_platform_admin(self.request.user)

    def _visible_codes(self):
        school_id = self._school_id()
        codes = RoleDefinition.objects.filter(
            Q(school__isnull=True) | Q(school_id=school_id)
        ).values_list("code", flat=True)
        codes = set(codes)
        if not self._is_admin():
            codes.discard(User.Role.CGA_ADMIN)
        return codes

    def _rows(self, code):
        school_id = self._school_id()
        rows = RoleDefinition.objects.filter(code=code).filter(
            Q(school__isnull=True) | Q(school_id=school_id)
        )
        local = next((row for row in rows if row.school_id == school_id), None)
        base = next((row for row in rows if row.school_id is None), None)
        return local, base

    def _users_count(self, code):
        return UserSchoolMembership.objects.filter(
            school_id=self._school_id(), role=code, is_active=True
        ).count()

    def _represent(self, code):
        local, base = self._rows(code)
        row = local or base
        if row is None:
            return None
        if local is None:
            scope = "global"
        elif base is None:
            scope = "school"
        else:
            scope = "override"
        return {
            "code": code,
            "name": row.name,
            "description": row.description,
            "permissions": sorted(row.permissions or []),
            "is_active": row.is_active,
            "is_system": bool(base and base.is_system),
            "scope": scope,
            "is_customized": scope == "override",
            "default_permissions": sorted(base.permissions or []) if base else [],
            "users_count": self._users_count(code),
        }

    def _get(self, code):
        if code not in self._visible_codes():
            raise NotFound("Type d'utilisateur introuvable pour cet établissement.")
        return self._represent(code)

    def _guard_changes(self, code, old_permissions, new_permissions, is_active=True):
        if code == User.Role.CGA_ADMIN:
            raise PermissionDenied("Le rôle administrateur ne s'adapte pas par établissement.")
        if self._is_admin():
            return
        added = set(new_permissions) - set(old_permissions)
        missing = added - request_permissions(self.request)
        if missing:
            raise serializers.ValidationError(
                {"permissions": (
                    "Vous ne pouvez pas accorder des permissions que vous n'avez pas : "
                    + ", ".join(sorted(missing)) + "."
                )}
            )
        own_role = effective_role(self.request.user, self._school_id())
        if code == own_role and (
            "roles.manage" not in new_permissions or not is_active
        ):
            raise serializers.ValidationError(
                {"permissions": "Vous ne pouvez pas retirer la gestion des rôles à votre propre rôle."}
            )

    def _audit(self, action_name, code, before, after):
        name = (after or before or {}).get("name") or code
        record_audit(
            user=self.request.user,
            action=action_name,
            school=School.objects.filter(pk=self._school_id()).first(),
            entity="RoleDefinition",
            entity_id=code,
            entity_repr=f"Rôle {name}",
            before=before,
            after=after,
            ip=self.request.META.get("REMOTE_ADDR"),
        )

    # -- actions ---------------------------------------------------------
    @extend_schema(responses=SchoolRoleSerializer(many=True))
    def list(self, request, school_pk=None):
        data = [self._represent(code) for code in sorted(self._visible_codes())]
        return Response(sorted(data, key=lambda row: row["name"].lower()))

    @extend_schema(responses=SchoolRoleSerializer)
    def retrieve(self, request, school_pk=None, code=None):
        return Response(self._get(code))

    @extend_schema(request=SchoolRoleSerializer, responses=SchoolRoleSerializer)
    @transaction.atomic
    def create(self, request, school_pk=None):
        serializer = SchoolRoleSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        code = data["code"]
        if RoleDefinition.objects.filter(code=code, school__isnull=True).exists():
            raise serializers.ValidationError(
                {"code": "Ce code est un rôle commun : modifiez-le avec PATCH pour l'adapter."}
            )
        if RoleDefinition.objects.filter(code=code, school_id=self._school_id()).exists():
            raise serializers.ValidationError({"code": "Ce type d'utilisateur existe déjà."})
        if not data.get("name"):
            raise serializers.ValidationError({"name": "Le libellé est obligatoire."})
        perms = data.get("permissions", [])
        self._guard_changes(code, [], perms)
        RoleDefinition.objects.create(
            code=code,
            school_id=self._school_id(),
            name=data["name"],
            description=data.get("description", ""),
            permissions=perms,
            is_active=data.get("is_active", True),
        )
        result = self._represent(code)
        self._audit("role_create", code, None, result)
        return Response(result, status=status.HTTP_201_CREATED)

    @extend_schema(request=SchoolRoleSerializer, responses=SchoolRoleSerializer)
    @transaction.atomic
    def partial_update(self, request, school_pk=None, code=None):
        before = self._get(code)
        serializer = SchoolRoleSerializer(data={"code": code, **request.data}, partial=True)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data
        if data.get("code", code) != code:
            raise serializers.ValidationError({"code": "Le code d'un rôle ne peut pas changer."})
        new_permissions = data.get("permissions", before["permissions"])
        is_active = data.get("is_active", before["is_active"])
        self._guard_changes(code, before["permissions"], new_permissions, is_active)
        local, base = self._rows(code)
        if local is None:
            local = RoleDefinition(
                code=code,
                school_id=self._school_id(),
                name=base.name,
                description=base.description,
                permissions=list(base.permissions or []),
                is_active=base.is_active,
            )
        local.name = data.get("name") or local.name
        if "description" in data:
            local.description = data["description"]
        local.permissions = new_permissions
        local.is_active = is_active
        local.save()
        result = self._represent(code)
        self._audit("role_update", code, before, result)
        return Response(result)

    @extend_schema(responses={204: None})
    @transaction.atomic
    def destroy(self, request, school_pk=None, code=None):
        before = self._get(code)
        local, base = self._rows(code)
        if local is None:
            raise serializers.ValidationError(
                {"detail": "Ce rôle n'est pas adapté pour cet établissement."}
            )
        if base is None and self._users_count(code):
            raise serializers.ValidationError(
                {"detail": "Ce rôle est attribué à des utilisateurs : réaffectez-les d'abord."}
            )
        if base is not None:
            self._guard_changes(code, before["permissions"], base.permissions or [], base.is_active)
        local.delete()
        self._audit("role_reset" if base else "role_delete", code, before, None)
        return Response(status=status.HTTP_204_NO_CONTENT)

    @extend_schema(request=None, responses=SchoolRoleSerializer)
    @action(detail=True, methods=["post"])
    def reset(self, request, school_pk=None, code=None):
        """POST /schools/{id}/roles/{code}/reset/ — revient à la définition globale."""
        local, base = self._rows(code)
        if base is None:
            raise serializers.ValidationError(
                {"detail": "Un rôle propre à l'établissement n'a pas de définition globale."}
            )
        if local is not None:
            self.destroy(request, school_pk=school_pk, code=code)
        return Response(self._represent(code))


class PermissionCatalogView(views.APIView):
    """GET /permissions/ — catalogue des permissions, groupées par module."""

    permission_classes = [permissions.IsAuthenticated]

    @extend_schema(operation_id="permissions_catalog", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(
            [
                {
                    "group": group,
                    "permissions": [
                        {"code": code, "label": label} for code, label in items.items()
                    ],
                }
                for group, items in PERMISSION_GROUPS.items()
            ]
        )


class PlanViewSet(viewsets.ModelViewSet):
    """Forfaits d'abonnement et leur tarification (écriture : administrateur)."""

    queryset = Plan.objects.all().prefetch_related("features")
    serializer_class = PlanSerializer
    permission_classes = [PlatformWriteOnly]
    filterset_fields = ["is_active", "currency", "billing_cycle"]
    search_fields = ["code", "name"]

    def perform_destroy(self, instance):
        if instance.subscriptions.exists():
            raise serializers.ValidationError(
                {"detail": "Ce forfait a des abonnements : désactivez-le plutôt."}
            )
        instance.delete()


class FeatureViewSet(viewsets.ModelViewSet):
    queryset = Feature.objects.all()
    serializer_class = FeatureSerializer
    permission_classes = [PlatformWriteOnly]


class SchoolViewSet(SchoolScopedViewSetMixin, AuditMixin, viewsets.ModelViewSet):
    """Établissements. Le promoteur modifie les informations et le logo
    (``school.edit``) ; création, suppression et configuration initiale sont
    réservées à l'administrateur."""

    school_lookup = "id"
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    filterset_fields = ["is_active"]
    search_fields = ["name", "legal_name"]
    permission_scope = "school"
    action_permissions = {
        "update": "school.edit",
        "partial_update": "school.edit",
        "logo": "school.edit",
    }

    def get_permissions(self):
        permissions_list = super().get_permissions()
        if self.action in ("create", "destroy", "setup"):
            permissions_list.append(IsSuperAdmin())
        return permissions_list

    def _target_school_id(self, serializer, creating):
        # L'établissement est l'objet lui-même (correction du 403 à la modification).
        return serializer.instance.pk if serializer.instance is not None else None

    def _validate_tenant_payload(self, serializer, creating):
        if creating:
            return
        if "is_active" in serializer.validated_data and not is_platform_admin(
            self.request.user
        ):
            serializer.validated_data.pop("is_active")
        return super()._validate_tenant_payload(serializer, creating)

    @extend_schema(
        request={"multipart/form-data": inline_serializer(
            name="SchoolLogoUpload", fields={"logo": serializers.ImageField()}
        )},
        responses=SchoolSerializer,
    )
    @action(detail=True, methods=["post", "delete"])
    def logo(self, request, pk=None):
        """POST /schools/{id}/logo/ (multipart, champ ``logo``) — DELETE pour retirer."""
        school = self.get_object()
        if request.method == "DELETE":
            school.logo = None
        else:
            serializer = SchoolSerializer(
                school, data={"logo": request.data.get("logo")}, partial=True,
                context={"request": request},
            )
            serializer.is_valid(raise_exception=True)
            school.logo = serializer.validated_data["logo"]
        school.save(update_fields=["logo", "updated_at"])
        record_audit(
            user=request.user, action="update", instance=school,
            after={"logo": school.logo.name if school.logo else None},
            ip=request.META.get("REMOTE_ADDR"),
        )
        return Response(SchoolSerializer(school, context={"request": request}).data)

    @action(detail=True, methods=["post"], url_path="setup")
    def setup(self, request, pk=None):
        """POST /schools/{id}/setup/ — configuration initiale (administrateur).

        Les directeurs sont facultatifs : ``directors`` associe un code de
        direction à l'identifiant d'un directeur existant ou à un nouveau
        compte (``{"username": …, "email": …}``). Les directions sans
        directeur sont listées dans ``pending_directors`` et pourront être
        pourvues plus tard via ``/schools/{id}/memberships/``.
        """
        school = self.get_object()
        sections = request.data.get("sections") or [
            {"code": "KINDERGARTEN", "name": "Maternelle"},
            {"code": "PRIMARY", "name": "Primaire"},
            {"code": "SECONDARY", "name": "Secondaire"},
        ]
        from academic.models import Direction
        from fees.models import FeeItem
        from treasury.models import CashBox, ExpenseCategory

        with transaction.atomic():
            for section in sections:
                direction, _ = Direction.objects.get_or_create(
                    school=school,
                    code=section["code"],
                    defaults={"name": section.get("name", section["code"])},
                )
                CashBox.objects.get_or_create(
                    school=school,
                    direction=direction,
                    code=section["code"][:3],
                    defaults={"label": f"Caisse {direction.name}"},
                )
                FeeItem.objects.get_or_create(
                    school=school,
                    direction=direction,
                    label="Scolarité",
                )
                ExpenseCategory.objects.get_or_create(
                    school=school,
                    direction=direction,
                    label="Dépenses générales",
                )
            SchoolSettings.objects.get_or_create(school=school)
            from treasury.services import default_school_fee_rule

            default_school_fee_rule(school)
            year_payload = {
                "school": school.pk,
                "name": request.data.get("school_year_name", ""),
                "start_date": request.data.get("start_date") or _default_year_start(),
                "end_date": request.data.get("end_date") or None,
                "is_active": True,
            }
            if not year_payload["end_date"]:
                start = serializers.DateField().to_internal_value(year_payload["start_date"])
                year_payload["end_date"] = start.replace(year=start.year + 1, month=7, day=31)
            existing_year = SchoolYear.objects.filter(
                school=school,
                name=SchoolYear.normalize_name(year_payload["name"]) or "__none__",
            ).first()
            if existing_year is None and not SchoolYear.objects.filter(
                school=school, is_active=True
            ).exists():
                year_serializer = SchoolYearSerializer(data=year_payload)
                year_serializer.is_valid(raise_exception=True)
                year_serializer.save()
            directors_report = _setup_directors(
                school, request.data.get("directors") or {}
            )
            owner_id = request.data.get("owner")
            owner = User.objects.filter(
                pk=owner_id, role__in=OWNER_ROLES, is_active=True
            ).first() if owner_id else None
            if owner:
                previous_owner = school.owner
                school.owner = owner
                school.save(update_fields=["owner", "updated_at"])
                UserSchoolMembership.objects.update_or_create(
                    user=owner,
                    school=school,
                    defaults={"role": owner.role, "is_primary": True, "is_active": True},
                )
                if previous_owner and previous_owner.pk != owner.pk:
                    send_notification(
                        "owner_unassigned",
                        user=previous_owner,
                        school=school,
                        message=f"La propriété de {school.name} vous a été retirée.",
                    )
                send_notification(
                    "owner_assigned",
                    user=owner,
                    school=school,
                    message=f"Vous êtes désormais propriétaire de {school.name}.",
                )
            record_audit(
                user=request.user,
                action="setup",
                instance=school,
                after={
                    "sections": [section.get("code") for section in sections],
                    "proprietaire": str(owner) if owner else None,
                    **directors_report,
                },
                ip=request.META.get("REMOTE_ADDR"),
            )
        body = SchoolSerializer(school, context={"request": request}).data
        body.update(directors_report)
        return Response(body, status=status.HTTP_200_OK)


def _default_year_start():
    from datetime import date

    from django.utils import timezone

    today = timezone.localdate()
    year = today.year if today.month >= 7 else today.year - 1
    return date(year, 9, 1).isoformat()


def _setup_directors(school, directors):
    """Affecte (ou crée) un directeur par direction ; signale celles sans directeur."""
    from academic.models import Direction

    assigned = []
    created_accounts = []
    if not isinstance(directors, dict):
        raise serializers.ValidationError(
            {"directors": "Objet attendu : {code_direction: id ou compte}."}
        )
    for direction in Direction.objects.filter(school=school).order_by("code"):
        spec = directors.get(direction.code) or directors.get(str(direction.pk))
        if not spec:
            continue
        if isinstance(spec, dict):
            username = (spec.get("username") or "").strip()
            if not username:
                raise serializers.ValidationError(
                    {"directors": f"{direction.code} : nom d'utilisateur requis."}
                )
            if User.objects.filter(username__iexact=username).exists():
                raise serializers.ValidationError(
                    {"directors": f"{direction.code} : « {username} » existe déjà."}
                )
            password = spec.get("password") or default_password()
            user = User(
                username=username,
                email=spec.get("email", ""),
                first_name=spec.get("first_name", ""),
                last_name=spec.get("last_name", ""),
                role=User.Role.DIRECTOR,
                must_change_password=True,
            )
            user.set_password(password)
            user.save()
            created_accounts.append(
                {
                    "direction": direction.code,
                    "user": user.pk,
                    "username": user.username,
                    "initial_password": None if spec.get("password") else password,
                }
            )
        else:
            user = User.objects.filter(pk=spec, is_active=True).first()
            if user is None:
                raise serializers.ValidationError(
                    {"directors": f"{direction.code} : directeur introuvable ou inactif."}
                )
        _attach_membership(user, school, User.Role.DIRECTOR, direction.pk)
        assigned.append({"direction": direction.code, "user": user.pk})
    staffed = set(
        UserSchoolMembership.objects.filter(
            school=school, role=User.Role.DIRECTOR, is_active=True,
            direction__isnull=False,
        ).values_list("direction__code", flat=True)
    )
    pending = [
        {"id": direction.pk, "code": direction.code, "name": direction.name}
        for direction in Direction.objects.filter(school=school).order_by("code")
        if direction.code not in staffed
    ]
    return {
        "directors_assigned": assigned,
        "directors_created": created_accounts,
        "pending_directors": pending,
    }


class SchoolYearViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    """Années scolaires. Activer une nouvelle année ne touche ni aux caisses
    ni aux dossiers des élèves : les inscriptions, dettes et transactions
    restent rattachées à leur année d'origine."""

    permission_scope = "school_years"
    action_permissions = {
        "activate": "school_years.manage",
        "copy_fee_scales": "fees.manage",
        "generate_debts": ("fees.manage", "debts.manage"),
        "summary": "school_years.view",
    }
    queryset = SchoolYear.objects.all().select_related("school")
    serializer_class = SchoolYearSerializer
    filterset_fields = ["school", "is_active"]

    def get_queryset(self):
        queryset = super().get_queryset()
        school = self.request.query_params.get("school")
        return queryset.filter(school=school) if school else queryset

    @action(detail=True, methods=["post"])
    def activate(self, request, pk=None):
        year = self.get_object()
        with transaction.atomic():
            SchoolYear.objects.filter(
                school_id=year.school_id, is_active=True
            ).exclude(pk=year.pk).update(is_active=False)
            year.is_active = True
            year.save(update_fields=["is_active", "updated_at"])
        return Response(SchoolYearSerializer(year).data)

    @extend_schema(responses=OpenApiTypes.OBJECT)
    @action(detail=True, methods=["get"])
    def summary(self, request, pk=None):
        """GET /school-years/{id}/summary/ — effectifs et mouvements de l'année."""
        from django.db.models import Sum

        from academic.models import StudentClassHistory
        from fees.models import StudentDebt
        from treasury.models import CashBox, Transaction

        year = self.get_object()
        enrollments = StudentClassHistory.objects.filter(school_year=year)
        transactions = Transaction.objects.filter(
            school_id=year.school_id,
            status=Transaction.Status.POSTED,
            date__range=(year.start_date, year.end_date),
        )
        totals = {}
        for currency in ("USD", "CDF"):
            scoped = transactions.filter(currency=currency)
            inflow = scoped.filter(type__in=Transaction.INFLOW_TYPES).aggregate(
                total=Sum("amount")
            )["total"] or 0
            outflow = scoped.exclude(type__in=Transaction.INFLOW_TYPES).aggregate(
                total=Sum("amount")
            )["total"] or 0
            totals[currency] = {"inflow": str(inflow), "outflow": str(outflow)}
        boxes = CashBox.objects.filter(school_id=year.school_id, is_active=True)
        return Response(
            {
                "school_year": SchoolYearSerializer(year).data,
                "students_enrolled": enrollments.values("student").distinct().count(),
                "classes": enrollments.values("school_class").distinct().count(),
                "debts": StudentDebt.objects.filter(school_year=year).count(),
                "transactions": totals,
                "cash_boxes": [
                    {
                        "id": box.pk,
                        "label": box.label,
                        "balance_usd": str(box.balance_usd),
                        "balance_cdf": str(box.balance_cdf),
                    }
                    for box in boxes
                ],
            }
        )

    def perform_create(self, serializer):
        """Création de l'année ; ``copy_fee_scales_from`` (id d'une année de
        l'établissement, facultatif) copie aussi ses barèmes, dans la même
        transaction : en cas d'erreur, rien n'est créé."""
        source_id = self.request.data.get("copy_fee_scales_from")
        if not source_id:
            return super().perform_create(serializer)
        if not has_permission(self.request, "fees.manage"):
            raise PermissionDenied("Votre rôle ne permet pas de copier les barèmes.")
        increase = _parse_increase(self.request.data.get("augmentation_pct"))
        with transaction.atomic():
            super().perform_create(serializer)
            year = serializer.instance
            from_year = SchoolYear.objects.filter(
                pk=source_id, school_id=year.school_id
            ).exclude(pk=year.pk).first()
            if from_year is None:
                raise serializers.ValidationError(
                    {"copy_fee_scales_from": ["Année scolaire introuvable dans cet établissement."]}
                )
            _copy_fee_scales(from_year, year, increase, self.request)

    @extend_schema(
        request=inline_serializer(
            name="CopyFeeScalesRequest",
            fields={
                "from_year": serializers.IntegerField(),
                "augmentation_pct": serializers.DecimalField(
                    max_digits=6, decimal_places=2, required=False
                ),
            },
        ),
        responses=OpenApiTypes.OBJECT,
    )
    @action(detail=True, methods=["post"], url_path="copy-fee-scales")
    def copy_fee_scales(self, request, pk=None):
        """POST /school-years/{id}/copy-fee-scales/ — copie les barèmes (et
        échéances) d'une autre année, avec une augmentation facultative en %."""
        year = self.get_object()
        from_year_id = request.data.get("from_year")
        if not from_year_id:
            return Response(
                {"from_year": ["Ce champ est requis."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        from_year = SchoolYear.objects.filter(
            pk=from_year_id, school_id=year.school_id
        ).exclude(pk=year.pk).first()
        if not from_year:
            return Response(
                {"from_year": ["Année scolaire introuvable."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        increase = _parse_increase(request.data.get("augmentation_pct"))
        copied = _copy_fee_scales(from_year, year, increase, request)
        return Response({"copied": copied, "school_year": year.pk})

    @action(detail=True, methods=["post"], url_path="generate-debts")
    def generate_debts(self, request, pk=None):
        """POST /school-years/{id}/generate-debts/ — génération idempotente des dettes."""
        from fees.services import generate_debts_for_year

        year = self.get_object()
        try:
            created = generate_debts_for_year(year)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_409_CONFLICT)
        return Response({"created": created, "school_year": year.id})


def _parse_increase(value):
    """Pourcentage d'augmentation (Decimal) ; vide = 0."""
    from decimal import Decimal, InvalidOperation

    if value in (None, ""):
        return Decimal("0")
    try:
        increase = Decimal(str(value).replace(",", "."))
    except InvalidOperation:
        raise serializers.ValidationError({"augmentation_pct": ["Pourcentage invalide."]})
    if not increase.is_finite() or increase <= Decimal("-100"):
        raise serializers.ValidationError({"augmentation_pct": ["Pourcentage invalide."]})
    return increase


def _shift_year(day, years):
    try:
        return day.replace(year=day.year + years)
    except ValueError:  # 29 février
        return day.replace(year=day.year + years, day=28)


def _copy_fee_scales(from_year, year, increase, request):
    """Copie les barèmes (et leurs échéances) de ``from_year`` vers ``year``.

    Les montants sont des Decimal arrondis au centime ; l'écart d'arrondi des
    échéances est reporté sur la dernière. Les barèmes déjà présents dans
    l'année cible sont conservés. Tout ou rien.
    """
    from decimal import Decimal, ROUND_HALF_UP

    from fees.models import FeeScale, Installment

    cents = Decimal("0.01")
    factor = Decimal("1") + increase / Decimal("100")
    years = year.start_date.year - from_year.start_date.year
    copied = 0
    with transaction.atomic():
        for scale in FeeScale.objects.filter(school_year=from_year).prefetch_related(
            "installments"
        ):
            amount = (scale.amount * factor).quantize(cents, rounding=ROUND_HALF_UP)
            new_scale, created = FeeScale.objects.get_or_create(
                fee_item=scale.fee_item,
                school_class=scale.school_class,
                school_year=year,
                defaults={"amount": amount, "currency": scale.currency},
            )
            if not created:
                continue
            copied += 1
            installments = list(scale.installments.all())
            values = [
                (item.amount * factor).quantize(cents, rounding=ROUND_HALF_UP)
                for item in installments
            ]
            if installments and sum(item.amount for item in installments) == scale.amount:
                values[-1] += amount - sum(values)
            Installment.objects.bulk_create(
                Installment(
                    fee_scale=new_scale,
                    rank=item.rank,
                    due_date=_shift_year(item.due_date, years),
                    amount=value,
                )
                for item, value in zip(installments, values)
            )
        record_audit(
            user=request.user,
            action="copy_fee_scales",
            instance=year,
            after={
                "depuis": from_year.name,
                "vers": year.name,
                "augmentation_pct": str(increase),
                "baremes_copies": copied,
            },
            ip=request.META.get("REMOTE_ADDR"),
        )
    return copied


class SubscriptionViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    """Abonnements : lecture par l'établissement, gestion par l'administrateur."""

    permission_scope = "subscriptions"
    queryset = Subscription.objects.all().select_related("school", "plan")
    serializer_class = SubscriptionSerializer
    filterset_fields = ["school", "plan", "status"]

    def get_permissions(self):
        permissions_list = super().get_permissions()
        if self.request.method not in permissions.SAFE_METHODS:
            permissions_list.append(IsSuperAdmin())
        return permissions_list

    @extend_schema(
        request=inline_serializer(
            name="SubscriptionRenewRequest",
            fields={"periods": serializers.IntegerField(required=False, min_value=1)},
        ),
        responses=SubscriptionSerializer,
    )
    @action(detail=True, methods=["post"])
    def renew(self, request, pk=None):
        """POST /subscriptions/{id}/renew/ — prolonge d'un ou plusieurs cycles de facturation."""
        from datetime import timedelta

        subscription = self.get_object()
        try:
            periods = int(request.data.get("periods", 1))
        except (TypeError, ValueError):
            periods = 0
        if periods < 1:
            return Response(
                {"periods": ["Nombre de périodes invalide."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        months = BILLING_CYCLE_MONTHS.get(subscription.billing_cycle, 12) * periods
        end = subscription.end_date
        subscription.end_date = add_months(end, months)
        if subscription.end_date <= end:
            subscription.end_date = end + timedelta(days=30 * months)
        subscription.status = Subscription.Status.ACTIVE
        subscription.save(update_fields=["end_date", "status", "updated_at"])
        return Response(SubscriptionSerializer(subscription).data)


class SchoolSettingsViewSet(SchoolScopedViewSetMixin, AuditMixin, viewsets.ModelViewSet):
    """Paramètres généraux : réservés au promoteur (``settings.manage``)."""

    permission_scope = "settings"
    action_permissions = {
        "list": ("settings.manage", "school.view"),
        "retrieve": ("settings.manage", "school.view"),
        "current": ("settings.manage", "school.view"),
    }
    queryset = SchoolSettings.objects.all()
    serializer_class = SchoolSettingsSerializer
    filterset_fields = ["school"]

    # Enregistrement des règles : tout ou rien (paramètres, répartition et journal).
    def perform_create(self, serializer):
        with transaction.atomic():
            instance = super().perform_create(serializer)
            _sync_revenue_split(instance, self.request.user)

    def perform_update(self, serializer):
        with transaction.atomic():
            instance = super().perform_update(serializer)
            _sync_revenue_split(instance, self.request.user)

    @extend_schema(responses=SchoolSettingsSerializer)
    @action(detail=False, methods=["get"])
    def current(self, request):
        """GET /settings/current/ — paramètres de l'établissement actif (créés au besoin)."""
        school_id = resolve_active_school_id(request, required=True)
        instance, _ = SchoolSettings.objects.get_or_create(school_id=school_id)
        return Response(SchoolSettingsSerializer(instance).data)


def _sync_revenue_split(settings_row, actor):
    """Applique la répartition personnel / fonctionnement à la règle des frais scolaires."""
    from treasury.models import AllocationRuleLine
    from treasury.services import default_school_fee_rule

    rule = default_school_fee_rule(settings_row.school)
    before = {
        line.bucket: line.percent for line in rule.lines.all()
    }
    changed = False
    for bucket, percent in (
        (AllocationRuleLine.Bucket.PERSONNEL, settings_row.revenue_split_personnel),
        (AllocationRuleLine.Bucket.OPERATIONS, settings_row.revenue_split_operations),
    ):
        if before.get(bucket) == percent:
            continue
        changed = True
        AllocationRuleLine.objects.update_or_create(
            rule=rule, bucket=bucket, defaults={"percent": percent}
        )
    if not changed:
        return
    record_audit(
        user=actor,
        action="update",
        instance=rule,
        school=settings_row.school,
        before={
            "personnel": str(before.get(AllocationRuleLine.Bucket.PERSONNEL, "")),
            "operations": str(before.get(AllocationRuleLine.Bucket.OPERATIONS, "")),
        },
        after={
            "personnel": str(settings_row.revenue_split_personnel),
            "operations": str(settings_row.revenue_split_operations),
        },
    )


class PlatformAPIView(views.APIView):
    permission_classes = [permissions.IsAuthenticated]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "bulk"

    def check_permissions(self, request):
        super().check_permissions(request)
        from core.permissions import IsSuperAdmin

        if not IsSuperAdmin().has_permission(request, self):
            raise PermissionDenied("Accès réservé au super administrateur.")


class PlatformOverviewView(PlatformAPIView):
    @extend_schema(operation_id="platform_overview", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(
            {
                "schools": School.objects.count(),
                "active_schools": School.objects.filter(is_active=True).count(),
                "users": User.objects.count(),
                "subscriptions": Subscription.objects.count(),
                "plans": Plan.objects.count(),
                "memberships": UserSchoolMembership.objects.count(),
            }
        )


class PlatformOwnerListView(PlatformAPIView):
    """GET /platform/owners/ — écoles affiliées et leur proviseur."""

    @extend_schema(
        operation_id="platform_owners_list",
        responses=SchoolOwnerSerializer(many=True),
    )
    def get(self, request):
        schools = (
            School.objects.filter(owner__isnull=False)
            .select_related("owner")
            .prefetch_related("user_memberships")
            .order_by("name")
        )
        school_id = request.query_params.get("school")
        if school_id and school_id.isdigit():
            schools = schools.filter(pk=int(school_id))
        owner_id = request.query_params.get("owner")
        if owner_id and owner_id.isdigit():
            schools = schools.filter(owner_id=int(owner_id))
        is_active = request.query_params.get("is_active")
        if is_active is not None and is_active.lower() in ("true", "false", "1", "0"):
            schools = schools.filter(is_active=is_active.lower() in ("true", "1"))
        search = request.query_params.get("search")
        if search:
            schools = schools.filter(
                Q(name__icontains=search)
                | Q(owner__username__icontains=search)
                | Q(owner__first_name__icontains=search)
                | Q(owner__last_name__icontains=search)
            )
        return Response(SchoolOwnerSerializer(schools, many=True).data)


class PlatformSchoolOwnerView(PlatformAPIView):
    """PATCH /platform/schools/{id}/owner/ — nommer ou délier un proviseur."""

    @extend_schema(
        operation_id="platform_school_owner_update",
        request=SchoolOwnerUpdateSerializer,
        responses=SchoolSerializer,
    )
    def patch(self, request, pk):
        school = School.objects.filter(pk=pk).first()
        if school is None:
            raise PermissionDenied("Établissement introuvable.")
        serializer = SchoolOwnerUpdateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        owner_id = serializer.validated_data["owner"]
        previous_owner = school.owner
        if owner_id is None:
            school.owner = None
            school.save(update_fields=["owner", "updated_at"])
            _audit_owner_change(request, school, previous_owner, None)
            if previous_owner:
                send_notification(
                    "owner_unassigned",
                    user=previous_owner,
                    school=school,
                    message=f"La propriété de {school.name} vous a été retirée.",
                )
            return Response(SchoolSerializer(school).data)

        owner = User.objects.filter(
            pk=owner_id, role__in=OWNER_ROLES, is_active=True
        ).first()
        if owner is None:
            raise serializers.ValidationError(
                {"owner": "Introuvable : le propriétaire doit être un promoteur actif."}
            )
        with transaction.atomic():
            school.owner = owner
            school.save(update_fields=["owner", "updated_at"])
            UserSchoolMembership.objects.update_or_create(
                user=owner,
                school=school,
                defaults={
                    "role": owner.role,
                    "is_primary": not owner.school_memberships.filter(
                        is_primary=True, is_active=True
                    ).exclude(school=school).exists(),
                    "is_active": True,
                },
            )
            _audit_owner_change(request, school, previous_owner, owner)
        if previous_owner and previous_owner.pk != owner.pk:
            send_notification(
                "owner_unassigned",
                user=previous_owner,
                school=school,
                message=f"La propriété de {school.name} vous a été retirée.",
            )
        send_notification(
            "owner_assigned",
            user=owner,
            school=school,
            message=f"Vous êtes désormais propriétaire de {school.name}.",
        )
        return Response(SchoolSerializer(school).data)

    @extend_schema(
        operation_id="platform_school_owner_clear",
        responses=SchoolSerializer,
    )
    def delete(self, request, pk):
        school = School.objects.filter(pk=pk).first()
        if school is None:
            raise PermissionDenied("Établissement introuvable.")
        previous_owner = school.owner
        school.owner = None
        school.save(update_fields=["owner", "updated_at"])
        _audit_owner_change(request, school, previous_owner, None)
        if previous_owner:
            send_notification(
                "owner_unassigned",
                user=previous_owner,
                school=school,
                message=f"La propriété de {school.name} vous a été retirée.",
            )
        return Response(SchoolSerializer(school).data)


def _user_label(user):
    if user is None:
        return None
    full_name = user.get_full_name()
    return f"{full_name} ({user.username})" if full_name else user.username


def _audit_owner_change(request, school, previous_owner, owner):
    record_audit(
        user=request.user,
        action="owner_change",
        instance=school,
        before={"proprietaire": _user_label(previous_owner)},
        after={"proprietaire": _user_label(owner)},
        ip=request.META.get("REMOTE_ADDR"),
    )


class PlatformSchoolToggleView(PlatformAPIView):
    action_name = "activate"

    @extend_schema(
        request=OpenApiTypes.OBJECT,
        responses=SchoolSerializer,
    )
    def post(self, request, pk):
        school = School.objects.filter(pk=pk).first()
        if school is None:
            raise PermissionDenied("Établissement introuvable.")
        school.is_active = self.action_name == "activate"
        school.save(update_fields=["is_active", "updated_at"])
        record_audit(
            user=request.user,
            action=self.action_name,
            instance=school,
            after={"is_active": school.is_active},
            ip=request.META.get("REMOTE_ADDR"),
        )
        return Response(SchoolSerializer(school).data)


@transaction.atomic
def _create_promoter(school, data):
    username = (data.get("username") or "").strip()
    password = data.get("password") or default_password()
    if not username:
        from rest_framework.exceptions import ValidationError

        raise ValidationError({"username": "Champ obligatoire."})
    if User.objects.filter(username=username).exists():
        from rest_framework.exceptions import ValidationError

        raise ValidationError({"username": "Ce nom d'utilisateur existe déjà."})
    user = User.objects.create_user(
        username=username,
        email=data.get("email", ""),
        first_name=data.get("first_name", ""),
        last_name=data.get("last_name", ""),
        password=password,
        role=User.Role.PROMOTER,
    )
    user.must_change_password = not data.get("password")
    user.save(update_fields=["must_change_password"])
    if school.owner_id is None:
        school.owner = user
        school.save(update_fields=["owner", "updated_at"])
    UserSchoolMembership.objects.create(
        user=user,
        school=school,
        role=User.Role.PROMOTER,
        is_primary=True,
        is_active=True,
    )
    return user, password


class PlatformPromoterCreateView(PlatformAPIView):
    @extend_schema(
        operation_id="platform_promoter_create",
        request=inline_serializer(
            name="PlatformPromoterCreateRequest",
            fields={
                "username": serializers.CharField(),
                "email": serializers.EmailField(required=False),
                "first_name": serializers.CharField(required=False),
                "last_name": serializers.CharField(required=False),
                "password": serializers.CharField(required=False, write_only=True),
            },
        ),
        responses=inline_serializer(
            name="PlatformPromoterCreateResponse",
            fields={
                "user": UserSerializer(),
                "initial_password": serializers.CharField(allow_null=True),
            },
        ),
    )
    def post(self, request, pk):
        school = School.objects.filter(pk=pk).first()
        if school is None:
            raise PermissionDenied("Établissement introuvable.")
        user, password = _create_promoter(school, request.data)
        record_audit(
            user=request.user,
            action="create",
            instance=user,
            school=school,
            entity_repr=f"Promoteur {_user_label(user)}",
            after={"username": user.username, "email": user.email, "role": user.role},
            ip=request.META.get("REMOTE_ADDR"),
        )
        return Response(
            {
                "user": UserSerializer(user).data,
                "initial_password": None if request.data.get("password") else password,
            },
            status=status.HTTP_201_CREATED,
        )


class PlatformUserListView(PlatformAPIView):
    @extend_schema(
        operation_id="platform_users_list",
        responses=UserSerializer(many=True),
    )
    def get(self, request):
        users = User.objects.all().prefetch_related("school_memberships").order_by("id")
        school = request.query_params.get("school")
        if school and school.isdigit():
            users = users.filter(school_memberships__school_id=int(school))
        return Response(UserSerializer(users.distinct()[:100], many=True).data)


class PlatformPlanCreateView(PlatformAPIView):
    @extend_schema(
        operation_id="platform_plan_create",
        request=PlanSerializer,
        responses=PlanSerializer,
    )
    def post(self, request):
        serializer = PlanSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        plan = serializer.save()
        return Response(PlanSerializer(plan).data, status=status.HTTP_201_CREATED)


class PublicPlanListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public"
    serializer_class = PublicPlanSerializer
    queryset = Plan.objects.all().order_by("name")


class AppInfoView(views.APIView):
    """GET /public/app-info/ — nom, logos et informations de déploiement (page d'accueil)."""

    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public"

    @extend_schema(operation_id="public_app_info", responses=OpenApiTypes.OBJECT)
    def get(self, request):
        return Response(app_info(request))


def app_info(request=None):
    def absolute(url):
        if url and request is not None and url.startswith("/"):
            return request.build_absolute_uri(url)
        return url

    def branding(filename):
        # URL non hachée : fonctionne même sans manifeste collectstatic.
        return "/" + settings.STATIC_URL.strip("/") + "/branding/" + filename

    return {
        "name": settings.APP_NAME,
        "tagline": settings.APP_TAGLINE,
        "organization": settings.APP_ORGANIZATION,
        "version": settings.APP_VERSION,
        "environment": settings.APP_ENVIRONMENT,
        "logo_url": absolute(settings.APP_LOGO_URL or branding("bshule-logo-color.svg")),
        "symbol_url": absolute(settings.APP_SYMBOL_URL or branding("bshule-symbol-color.svg")),
        "favicon_url": absolute(settings.APP_FAVICON_URL or branding("bshule-favicon.svg")),
        "partner_logo_url": absolute(settings.APP_PARTNER_LOGO_URL) or None,
        "api_url": absolute("/api/"),
        "docs_url": absolute("/api/docs/"),
        "frontend_url": settings.FRONTEND_URL,
        "support_email": settings.APP_SUPPORT_EMAIL or None,
        "language": "fr",
    }


class PublicSchoolListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public"
    serializer_class = PublicSchoolSerializer

    def get_queryset(self):
        return School.objects.filter(is_active=True).order_by("name")
