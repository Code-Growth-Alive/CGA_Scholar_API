from rest_framework import viewsets

from core.views import CreatedByMixin, RoleAssignmentGuard, SchoolScopedViewSetMixin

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
    CashierClassSerializer,
    CashierStudentSerializer,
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


class StaffViewSet(SchoolScopedViewSetMixin, RoleAssignmentGuard, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "supervisor"}
    queryset = Staff.objects.all().select_related("school", "direction")
    serializer_class = StaffSerializer
    filterset_fields = ["school", "direction", "staff_type", "is_active"]
    search_fields = ["username", "first_name", "last_name", "employee_number"]


class StudentViewSet(SchoolScopedViewSetMixin, RoleAssignmentGuard, CreatedByMixin, viewsets.ModelViewSet):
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


class CashierStudentViewSet(SchoolScopedViewSetMixin, viewsets.ReadOnlyModelViewSet):
    """Recherche d'élèves pour les caissiers (champs limités, lecture seule)."""

    allowed_roles = {"cashier"}
    queryset = Student.objects.all().select_related("school")
    serializer_class = CashierStudentSerializer
    filterset_fields = ["school", "is_active"]
    search_fields = ["matricule", "username", "first_name", "last_name"]


class CashierClassViewSet(SchoolScopedViewSetMixin, viewsets.ReadOnlyModelViewSet):
    """Liste des classes pour les caissiers (lecture seule)."""

    allowed_roles = {"cashier"}
    school_lookup = "direction__school"
    queryset = Class.objects.all().select_related("direction")
    serializer_class = CashierClassSerializer
    filterset_fields = ["direction", "level"]
    search_fields = ["name", "option"]


class AssignmentViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "supervisor"}
    school_lookup = "school_year__school"
    """GET /assignments?staff=&class=&year= — matrice enseignant ↔ classe/matière."""

    queryset = Assignment.objects.all().select_related(
        "staff", "school_class", "school_year"
    )
    serializer_class = AssignmentSerializer
    filterset_fields = ["staff", "school_class", "school_year", "subject"]
