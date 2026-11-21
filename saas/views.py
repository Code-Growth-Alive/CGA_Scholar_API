from django.conf import settings
from django.contrib.auth import get_user_model
from django.utils.crypto import get_random_string
from django.db import transaction
from django.db.models import Q
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import generics, permissions, serializers, status, viewsets, views
from rest_framework.decorators import action
from rest_framework.exceptions import PermissionDenied
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from core.models import AuditLog
from core.notifications import send_notification
from core.permissions import IsSchoolOwner
from core.tenancy import (
    clear_active_school,
    is_platform_admin,
    set_active_school,
)
from core.views import (
    CreatedByMixin,
    SchoolScopedViewSetMixin,
    accessible_school_ids,
)

from .models import (
    Feature,
    Plan,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
    UserSchoolMembership,
)
from .serializers import (
    ActiveSchoolSerializer,
    AdminResetPasswordSerializer,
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

ADMIN_ROLES = {
    User.Role.PROMOTER,
    User.Role.DIRECTOR,
    User.Role.CGA_ADMIN,
}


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


class SchoolMembershipViewSet(viewsets.ModelViewSet):
    """Affiliations d'une école, gérées par son proviseur."""

    serializer_class = UserSchoolMembershipSerializer
    permission_classes = [permissions.IsAuthenticated, IsSchoolOwner]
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
        AuditLog.objects.create(
            user=self.request.user,
            school_id=self.kwargs.get("school_pk"),
            action=action,
            entity="UserSchoolMembership",
            entity_id=str(instance.pk),
            before=before,
            after={"user": instance.user_id, "role": instance.role, "is_active": instance.is_active},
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
        before = {"user": instance.user_id, "role": instance.role, "is_active": instance.is_active}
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


class UserViewSet(CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director"}
    queryset = User.objects.all().order_by("username")
    serializer_class = UserSerializer
    filterset_fields = ["role", "is_active"]
    search_fields = ["username", "first_name", "last_name", "email"]

    def _guard_role_assignment(self, serializer):
        if "role" not in getattr(serializer, "validated_data", {}):
            return
        if not is_platform_admin(self.request.user):
            raise PermissionDenied("L'attribution d'un rôle est réservée à l'administrateur.")

    def perform_create(self, serializer):
        self._guard_role_assignment(serializer)
        super().perform_create(serializer)
        user = serializer.instance
        send_notification(
            "access_updated",
            user=user,
            message=f"Votre compte a été créé avec le rôle {user.get_role_display() or 'utilisateur'}.",
            include_school=False,
        )

    def perform_update(self, serializer):
        self._guard_role_assignment(serializer)
        user = serializer.instance
        previous_role = user.role
        previous_active = user.is_active
        super().perform_update(serializer)
        if previous_role != user.role or previous_active != user.is_active:
            primary = user.school_memberships.filter(
                is_active=True, is_primary=True
            ).select_related("school").first()
            send_notification(
                "access_updated",
                user=user,
                school=primary.school if primary else None,
                message=(
                    f"Votre rôle est désormais {user.get_role_display() or 'utilisateur'} "
                    f"et votre compte est {'actif' if user.is_active else 'inactif'}."
                ),
            )

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if is_platform_admin(user):
            return queryset
        school_ids = accessible_school_ids(user)
        if not school_ids:
            return queryset.none()
        return queryset.filter(
            Q(school_memberships__school_id__in=school_ids,
              school_memberships__is_active=True)
            | Q(staff__school_id__in=school_ids)
            | Q(student__school_id__in=school_ids)
        ).distinct()

    @action(detail=True, methods=["post"], url_path="reset-password")
    def reset_password(self, request, pk=None):
        """POST /users/{id}/reset-password/ — réinitialisation par un admin."""
        requester = request.user
        if not (requester.is_superuser or requester.role in ADMIN_ROLES):
            return Response(
                {"detail": "Action réservée aux administrateurs."},
                status=status.HTTP_403_FORBIDDEN,
            )

        user = self.get_object()
        serializer = AdminResetPasswordSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        new_password = serializer.validated_data.get("new_password") or get_random_string(12)
        if serializer.validated_data.get("new_password"):
            _validate_password(new_password, user)
        user.set_password(new_password)
        user.failed_attempts = 0
        user.locked_until = None
        user.save(update_fields=["password", "failed_attempts", "locked_until"])
        send_notification(
            "admin_password_reset",
            user=user,
            message=(
                "Un administrateur a réinitialisé votre mot de passe. "
                f"Votre nouveau mot de passe est : {new_password}"
            ),
            include_school=False,
        )
        return Response(
            {
                "detail": "Mot de passe réinitialisé.",
                "username": user.username,
                "new_password": new_password,
            }
        )


class PlanViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Plan.objects.all()
    serializer_class = PlanSerializer


class FeatureViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Feature.objects.all()
    serializer_class = FeatureSerializer


class SchoolViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    school_lookup = "id"
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    filterset_fields = ["is_active"]
    search_fields = ["name", "legal_name"]

    def get_permissions(self):
        permissions_list = super().get_permissions()
        from core.views import RolePermission
        from core.permissions import IsSuperAdmin

        if self.action == "create":
            permissions_list.append(IsSuperAdmin())
        return [*permissions_list, RolePermission()]

    allowed_roles = {"cga_admin", "promoter", "director"}

    def _validate_tenant_payload(self, serializer, creating):
        if creating:
            return
        return super()._validate_tenant_payload(serializer, creating)

    @action(detail=True, methods=["post"], url_path="setup")
    def setup(self, request, pk=None):
        if not (request.user.is_superuser or request.user.role == User.Role.CGA_ADMIN):
            return Response(
                {"detail": "Action réservée à l'administrateur CGA."},
                status=status.HTTP_403_FORBIDDEN,
            )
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
            SchoolYear.objects.get_or_create(
                school=school,
                name=request.data.get("school_year_name", "2026-2027"),
                defaults={
                    "start_date": request.data.get("start_date", "2026-09-01"),
                    "end_date": request.data.get("end_date", "2027-06-30"),
                    "is_active": True,
                },
            )
            owner_id = request.data.get("owner")
            owner = User.objects.filter(
                pk=owner_id, role=User.Role.DIRECTOR, is_active=True
            ).first()
            if owner:
                previous_owner = school.owner
                school.owner = owner
                school.save(update_fields=["owner", "updated_at"])
                UserSchoolMembership.objects.update_or_create(
                    user=owner,
                    school=school,
                    defaults={"role": User.Role.DIRECTOR, "is_primary": True, "is_active": True},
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
        return Response(SchoolSerializer(school).data, status=status.HTTP_200_OK)


class SchoolYearViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director"}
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

    @action(detail=True, methods=["post"], url_path="copy-fee-scales")
    def copy_fee_scales(self, request, pk=None):
        year = self.get_object()
        from_year_id = request.data.get("from_year")
        if not from_year_id:
            return Response(
                {"from_year": ["Ce champ est requis."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        from fees.models import FeeScale
        from_year = SchoolYear.objects.filter(
            pk=from_year_id, school_id=year.school_id
        ).first()
        if not from_year:
            return Response(
                {"from_year": ["Année scolaire introuvable."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            increase = float(request.data.get("augmentation_pct", 0))
        except (TypeError, ValueError):
            return Response(
                {"augmentation_pct": ["Pourcentage invalide."]},
                status=status.HTTP_400_BAD_REQUEST,
            )
        factor = 1 + increase / 100
        copied = 0
        for scale in FeeScale.objects.filter(school_year=from_year):
            _, created = FeeScale.objects.get_or_create(
                fee_item=scale.fee_item,
                school_class=scale.school_class,
                school_year=year,
                defaults={
                    "amount": scale.amount * factor,
                    "currency": scale.currency,
                },
            )
            copied += int(created)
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


class SubscriptionViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director"}
    queryset = Subscription.objects.all().select_related("school", "plan")
    serializer_class = SubscriptionSerializer
    filterset_fields = ["school", "plan"]


class SchoolSettingsViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director"}
    queryset = SchoolSettings.objects.all()
    serializer_class = SchoolSettingsSerializer
    filterset_fields = ["school"]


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
            School.objects.filter(owner__role=User.Role.DIRECTOR)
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
            if previous_owner:
                send_notification(
                    "owner_unassigned",
                    user=previous_owner,
                    school=school,
                    message=f"La propriété de {school.name} vous a été retirée.",
                )
            return Response(SchoolSerializer(school).data)

        owner = User.objects.filter(
            pk=owner_id, role=User.Role.DIRECTOR, is_active=True
        ).first()
        if owner is None:
            raise serializers.ValidationError(
                {"owner": "Introuvable : le propriétaire doit être un proviseur actif."}
            )
        with transaction.atomic():
            school.owner = owner
            school.save(update_fields=["owner", "updated_at"])
            UserSchoolMembership.objects.update_or_create(
                user=owner,
                school=school,
                defaults={
                    "role": User.Role.DIRECTOR,
                    "is_primary": True,
                    "is_active": True,
                },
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
        if previous_owner:
            send_notification(
                "owner_unassigned",
                user=previous_owner,
                school=school,
                message=f"La propriété de {school.name} vous a été retirée.",
            )
        return Response(SchoolSerializer(school).data)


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
        return Response(SchoolSerializer(school).data)


@transaction.atomic
def _create_promoter(school, data):
    username = (data.get("username") or "").strip()
    password = data.get("password") or get_random_string(16)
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
        return Response(
            {
                "user": UserSerializer(user).data,
                "initial_password": password if request.data.get("password") else None,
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


class PublicSchoolListView(generics.ListAPIView):
    permission_classes = [permissions.AllowAny]
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "public"
    serializer_class = PublicSchoolSerializer

    def get_queryset(self):
        return School.objects.filter(is_active=True).order_by("name")
