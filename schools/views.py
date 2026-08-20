from rest_framework import viewsets, permissions

from .models import School, SchoolYear, SchoolClass
from .serializers import SchoolSerializer, SchoolYearSerializer, SchoolClassSerializer
from users.permissions import IsPromoteur, IsDirecteurOrAbove, IsProviseurOrAbove


class SchoolViewSet(viewsets.ModelViewSet):
    """
    Gestion des écoles.
    Seul le promoteur peut créer/modifier/supprimer.
    """

    queryset = School.objects.all()
    serializer_class = SchoolSerializer
    search_fields = ["name"]
    filterset_fields = ["school_type", "is_active"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsPromoteur()]


class SchoolYearViewSet(viewsets.ModelViewSet):
    """
    Gestion des années scolaires.
    Directeur et promoteur peuvent créer/modifier.
    """

    queryset = SchoolYear.objects.select_related("school").all()
    serializer_class = SchoolYearSerializer
    filterset_fields = ["school", "is_active"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsDirecteurOrAbove()]


class SchoolClassViewSet(viewsets.ModelViewSet):
    """
    Gestion des classes.
    Proviseur et au-dessus peuvent créer/modifier.
    """

    queryset = SchoolClass.objects.select_related("school_year").all()
    serializer_class = SchoolClassSerializer
    search_fields = ["name"]
    filterset_fields = ["school_year", "school_type"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsProviseurOrAbove()]
