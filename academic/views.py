from rest_framework import viewsets

from core.views import CreatedByMixin

from .models import (
    Assignment,
    Class,
    Direction,
    Staff,
    Student,
    StudentClassHistory,
)
from .serializers import (
    AssignmentSerializer,
    ClassSerializer,
    DirectionSerializer,
    StaffSerializer,
    StudentClassHistorySerializer,
    StudentSerializer,
)


class DirectionViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = Direction.objects.all()
    serializer_class = DirectionSerializer
    filterset_fields = ["school", "code"]
    search_fields = ["name"]


class ClassViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = Class.objects.all().select_related("direction")
    serializer_class = ClassSerializer
    filterset_fields = ["direction", "level"]
    search_fields = ["name", "option"]


class StaffViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = Staff.objects.all().select_related("school", "direction")
    serializer_class = StaffSerializer
    filterset_fields = ["school", "direction", "staff_type", "is_active"]
    search_fields = ["username", "first_name", "last_name", "employee_number"]


class StudentViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = Student.objects.all().select_related("school")
    serializer_class = StudentSerializer
    filterset_fields = ["school", "is_active"]
    search_fields = ["username", "first_name", "last_name", "matricule"]


class StudentClassHistoryViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = StudentClassHistory.objects.all().select_related(
        "student", "school_class", "school_year"
    )
    serializer_class = StudentClassHistorySerializer
    filterset_fields = ["student", "school_class", "school_year"]


class AssignmentViewSet(CreatedByMixin, viewsets.ModelViewSet):
    """GET /assignments?staff=&class=&year= — matrice enseignant ↔ classe/matière."""

    queryset = Assignment.objects.all().select_related(
        "staff", "school_class", "school_year"
    )
    serializer_class = AssignmentSerializer
    filterset_fields = ["staff", "school_class", "school_year", "subject"]
