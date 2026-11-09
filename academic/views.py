from rest_framework import viewsets

from core.views import CreatedByMixin, SchoolScopedViewSetMixin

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


class DirectionViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "supervisor"}
    queryset = Direction.objects.all()
    serializer_class = DirectionSerializer
    filterset_fields = ["school", "code"]
    search_fields = ["name"]


class ClassViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "supervisor"}
    school_lookup = "direction__school"
    queryset = Class.objects.all().select_related("direction")
    serializer_class = ClassSerializer
    filterset_fields = ["direction", "level"]
    search_fields = ["name", "option"]


class StaffViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "supervisor"}
    queryset = Staff.objects.all().select_related("school", "direction")
    serializer_class = StaffSerializer
    filterset_fields = ["school", "direction", "staff_type", "is_active"]
    search_fields = ["username", "first_name", "last_name", "employee_number"]


class StudentViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "supervisor"}
    queryset = Student.objects.all().select_related("school")
    serializer_class = StudentSerializer
    filterset_fields = ["school", "is_active"]
    search_fields = ["username", "first_name", "last_name", "matricule"]


class StudentClassHistoryViewSet(
    SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet
):
    allowed_roles = {"promoter", "director", "supervisor"}
    school_lookup = "school_year__school"
    queryset = StudentClassHistory.objects.all().select_related(
        "student", "school_class", "school_year"
    )
    serializer_class = StudentClassHistorySerializer
    filterset_fields = ["student", "school_class", "school_year"]


class AssignmentViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "supervisor"}
    school_lookup = "school_year__school"
    """GET /assignments?staff=&class=&year= — matrice enseignant ↔ classe/matière."""

    queryset = Assignment.objects.all().select_related(
        "staff", "school_class", "school_year"
    )
    serializer_class = AssignmentSerializer
    filterset_fields = ["staff", "school_class", "school_year", "subject"]
