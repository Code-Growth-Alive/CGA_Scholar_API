from django.contrib.auth import get_user_model
from rest_framework import generics, permissions, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken
from rest_framework_simplejwt.views import TokenObtainPairView, TokenRefreshView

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
    FeatureSerializer,
    LogoutSerializer,
    MeSerializer,
    PlanSerializer,
    SchoolSerializer,
    SchoolSettingsSerializer,
    SchoolYearSerializer,
    SubscriptionSerializer,
    UserSerializer,
)

User = get_user_model()


class LoginView(TokenObtainPairView):
    """POST /auth/login/ — renvoie les JWT access + refresh."""


class RefreshView(TokenRefreshView):
    """POST /auth/refresh/ — renouvelle le jeton refresh."""


class LogoutView(generics.GenericAPIView):
    """POST /auth/logout/ — révoque (blackliste) le jeton refresh."""

    serializer_class = LogoutSerializer
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        refresh = request.data.get("refresh")
        if refresh:
            RefreshToken(refresh).blacklist()
        return Response({"detail": "Déconnexion effectuée."})


class MeView(generics.RetrieveAPIView):
    """GET /me/ — le profil de l'utilisateur authentifié."""

    serializer_class = MeSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        return self.request.user


class UserViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = User.objects.all().order_by("username")
    serializer_class = UserSerializer
    filterset_fields = ["role", "is_active"]
    search_fields = ["username", "first_name", "last_name", "email"]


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
