from collections import defaultdict
from decimal import Decimal

from django.db.models import Q
from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema
from rest_framework import viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.approvals import ApprovalRequiredMixin
from core.rbac import has_permission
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
    """Directions (sections) : maternelle, primaire, secondaire."""

    permission_scope = "directions"
    direction_lookup = "id"
    queryset = Direction.objects.all()
    serializer_class = DirectionSerializer
    filterset_fields = ["school", "code"]
    search_fields = ["name"]


class ClassViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    permission_scope = "classes"
    school_lookup = "direction__school"
    direction_lookup = "direction"
    queryset = Class.objects.all().select_related("direction")
    serializer_class = ClassSerializer
    filterset_fields = ["direction", "level"]
    search_fields = ["name", "option"]


class StaffViewSet(
    ApprovalRequiredMixin,
    SchoolScopedViewSetMixin,
    RoleAssignmentGuard,
    CreatedByMixin,
    viewsets.ModelViewSet,
):
    permission_scope = "staff"
    approval_actions = ("destroy",)
    direction_lookup = "direction"
    direction_nullable = True
    queryset = Staff.objects.all().select_related("school", "direction")
    serializer_class = StaffSerializer
    filterset_fields = ["school", "direction", "staff_type", "is_active"]
    search_fields = ["username", "first_name", "last_name", "employee_number"]


class StudentViewSet(
    ApprovalRequiredMixin,
    SchoolScopedViewSetMixin,
    RoleAssignmentGuard,
    CreatedByMixin,
    viewsets.ModelViewSet,
):
    """Élèves. ``?school_year=`` limite la liste aux élèves inscrits cette année-là,
    ``?school_class=`` à une classe (inscription de l'année choisie)."""

    permission_scope = "students"
    action_permissions = {"record": "students.view"}
    approval_actions = ("destroy",)
    direction_lookup = "class_history__school_class__direction"
    school_year_lookup = "class_history__school_year"
    school_year_explicit_only = True
    queryset = Student.objects.all().select_related("school")
    serializer_class = StudentSerializer
    filterset_fields = ["school", "is_active"]
    search_fields = ["username", "first_name", "last_name", "matricule"]

    def get_queryset(self):
        queryset = super().get_queryset()
        school_class = self.request.query_params.get("school_class")
        if school_class and school_class.isdigit():
            condition = Q(class_history__school_class_id=int(school_class))
            year = self.selected_school_year()
            if year is not None:
                condition &= Q(class_history__school_year=year)
            else:
                condition &= Q(class_history__end_date__isnull=True)
            queryset = queryset.filter(condition).distinct()
        return queryset

    @extend_schema(responses=OpenApiTypes.OBJECT)
    @action(detail=True, methods=["get"])
    def record(self, request, pk=None):
        """GET /students/{id}/record/ — dossier complet de l'élève.

        Identité, historique des classes (années antérieures comprises) et
        situation financière. Les notes viendront dans une prochaine version.
        """
        student = self.get_object()
        history = (
            StudentClassHistory.objects.filter(student=student)
            .select_related("school_class__direction", "school_year")
            .order_by("-school_year__start_date", "-start_date")
        )
        year_filter = self.request.query_params.get("school_year")

        finance = None
        if has_permission(request, "debts.view"):
            from fees.models import StudentDebt

            debts = StudentDebt.objects.filter(student=student).select_related(
                "fee_item", "school_year"
            )
            if year_filter and year_filter.isdigit():
                debts = debts.filter(school_year_id=int(year_filter))
            totals = defaultdict(lambda: {"due": Decimal("0"), "paid": Decimal("0"), "remaining": Decimal("0")})
            rows = []
            for debt in debts:
                paid = debt.amount_paid
                remaining = debt.net_due - paid
                totals[debt.currency]["due"] += debt.net_due
                totals[debt.currency]["paid"] += paid
                totals[debt.currency]["remaining"] += remaining
                rows.append(
                    {
                        "id": debt.pk,
                        "fee_item": debt.fee_item.label,
                        "school_year": debt.school_year.name,
                        "currency": debt.currency,
                        "net_due": str(debt.net_due),
                        "paid": str(paid),
                        "remaining": str(remaining),
                        "status": debt.solvency_status,
                    }
                )
            finance = {
                "debts": rows,
                "totals": {
                    currency: {key: str(value) for key, value in values.items()}
                    for currency, values in totals.items()
                },
            }

        current = history.filter(end_date__isnull=True).first() or history.first()
        return Response(
            {
                "student": StudentSerializer(student, context={"request": request}).data,
                "current_class": StudentClassHistorySerializer(current).data if current else None,
                "class_history": StudentClassHistorySerializer(history, many=True).data,
                "finance": finance,
            }
        )


class StudentClassHistoryViewSet(
    SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet
):
    """Inscriptions par année. Une nouvelle inscription génère les dettes de la classe."""

    permission_scope = "enrollments"
    school_lookup = "school_year__school"
    direction_lookup = "school_class__direction"
    school_year_lookup = "school_year"
    queryset = StudentClassHistory.objects.all().select_related(
        "student", "school_class", "school_year"
    )
    serializer_class = StudentClassHistorySerializer
    filterset_fields = ["student", "school_class", "school_year"]

    def perform_create(self, serializer):
        super().perform_create(serializer)
        from fees.services import generate_debts_for_enrollment

        generate_debts_for_enrollment(serializer.instance)


class CashierStudentViewSet(SchoolScopedViewSetMixin, viewsets.ReadOnlyModelViewSet):
    """Recherche d'élèves pour la perception (champs limités, lecture seule)."""

    required_permissions = ("students.view", "finance.inflow")
    direction_lookup = "class_history__school_class__direction"
    queryset = Student.objects.all().select_related("school")
    serializer_class = CashierStudentSerializer
    filterset_fields = ["school", "is_active"]
    search_fields = ["matricule", "username", "first_name", "last_name"]


class CashierClassViewSet(SchoolScopedViewSetMixin, viewsets.ReadOnlyModelViewSet):
    """Liste des classes pour la perception (lecture seule)."""

    required_permissions = ("classes.view", "finance.inflow")
    school_lookup = "direction__school"
    direction_lookup = "direction"
    queryset = Class.objects.all().select_related("direction")
    serializer_class = CashierClassSerializer
    filterset_fields = ["direction", "level"]
    search_fields = ["name", "option"]


class AssignmentViewSet(SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet):
    """GET /assignments?staff=&school_class=&school_year= — matrice enseignant ↔ classe/matière."""

    permission_scope = "assignments"
    school_lookup = "school_year__school"
    direction_lookup = "school_class__direction"
    school_year_lookup = "school_year"
    queryset = Assignment.objects.all().select_related(
        "staff", "school_class", "school_year"
    )
    serializer_class = AssignmentSerializer
    filterset_fields = ["staff", "school_class", "school_year", "subject"]
