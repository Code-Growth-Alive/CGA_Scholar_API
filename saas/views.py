from django.conf import settings
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
from django.utils.crypto import get_random_string
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenRefreshView, TokenVerifyView

from core.views import CreatedByMixin

from .models import (
    Feature,
    Plan,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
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
    queryset = User.objects.all().order_by("username")
    serializer_class = UserSerializer
    filterset_fields = ["role", "is_active"]
    search_fields = ["username", "first_name", "last_name", "email"]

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


class SchoolViewSet(viewsets.ModelViewSet):
    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    filterset_fields = ["is_active"]
    search_fields = ["name", "legal_name"]


class SchoolYearViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = SchoolYear.objects.all().select_related("school")
    serializer_class = SchoolYearSerializer
    filterset_fields = ["school", "is_active"]

    def get_queryset(self):
        school = self.request.query_params.get("school")
        return self.queryset.filter(school=school) if school else self.queryset

    @action(detail=True, methods=["post"], url_path="generate-debts")
    def generate_debts(self, request, pk=None):
        """POST /school-years/{id}/generate-debts/ — génération idempotente des dettes."""
        from fees.services import generate_debts_for_year

        year = self.get_object()
        created = generate_debts_for_year(year)
        return Response({"created": created, "school_year": year.id})


class SubscriptionViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = Subscription.objects.all().select_related("school", "plan")
    serializer_class = SubscriptionSerializer
    filterset_fields = ["school", "plan"]


class SchoolSettingsViewSet(viewsets.ModelViewSet):
    queryset = SchoolSettings.objects.all()
    serializer_class = SchoolSettingsSerializer
    filterset_fields = ["school"]
