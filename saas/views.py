from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils.crypto import get_random_string
from django.db import transaction
from django.db.models import Q
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from core.views import CreatedByMixin, SchoolScopedViewSetMixin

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
    AdminResetPasswordSerializer,
    ChangePasswordSerializer,
    FeatureSerializer,
    ForgotPasswordSerializer,
    LoginSerializer,
    LogoutSerializer,
    MeSerializer,
    PlanSerializer,
    RegisterSerializer,
    ResetPasswordSerializer,
    SchoolSerializer,
    SchoolSettingsSerializer,
    SchoolYearSerializer,
    SubscriptionSerializer,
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
        serializer.save()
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
            try:
                send_mail(
                    "Réinitialisation de votre mot de passe",
                    f"Utilisez ce lien pour réinitialiser votre mot de passe : {reset_url}",
                    settings.DEFAULT_FROM_EMAIL,
                    [serializer.user.email],
                    fail_silently=True,
                )
            except Exception:
                pass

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
        serializer.save()
        return Response({"detail": "Mot de passe réinitialisé."})


class MeView(generics.RetrieveUpdateAPIView):
    """GET/PATCH /me/ — profil de l'utilisateur authentifié."""

    serializer_class = MeSerializer
    permission_classes = [permissions.IsAuthenticated]
    http_method_names = ["get", "patch", "head", "options"]

    def get_object(self):
        return self.request.user


class UserViewSet(CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director"}
    queryset = User.objects.all().order_by("username")
    serializer_class = UserSerializer
    filterset_fields = ["role", "is_active"]
    search_fields = ["username", "first_name", "last_name", "email"]

    def get_queryset(self):
        queryset = super().get_queryset()
        user = self.request.user
        if user.is_superuser or user.role == User.Role.CGA_ADMIN:
            return queryset
        school_ids = list(
            user.school_memberships.values_list("school_id", flat=True)
        )
        if not school_ids:
            return queryset
        return queryset.filter(
            Q(school_memberships__school_id__in=school_ids)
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
        return [*permissions_list, RolePermission()]

    allowed_roles = {"cga_admin", "promoter", "director"}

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
                pk=owner_id, role__in=[User.Role.DIRECTOR, User.Role.PROMOTER]
            ).first()
            if owner:
                school.owner = owner
                school.save(update_fields=["owner", "updated_at"])
                UserSchoolMembership.objects.get_or_create(
                    user=owner, school=school, defaults={"is_primary": True}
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
    queryset = Subscription.objects.all().select_related("school", "plan")
    serializer_class = SubscriptionSerializer
    filterset_fields = ["school", "plan"]


class SchoolSettingsViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director"}
    queryset = SchoolSettings.objects.all()
    serializer_class = SchoolSettingsSerializer
    filterset_fields = ["school"]
