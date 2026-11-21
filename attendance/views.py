from drf_spectacular.utils import extend_schema
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView
from core.views import CreatedByMixin, RolePermission, SchoolScopedViewSetMixin

from .models import (
    AttendanceCorrection,
    AttendanceLine,
    AttendancePeriod,
    AttendanceSession,
    build_attendance_report,
)
from .serializers import (
    AttendanceCorrectionSerializer,
    AttendanceLineSerializer,
    AttendancePeriodSheetSerializer,
    AttendanceSessionSerializer,
)


class AttendanceSessionViewSet(
    SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet
):
    allowed_roles = {"promoter", "director", "supervisor"}
    queryset = AttendanceSession.objects.all().select_related(
        "direction", "school_year", "school"
    )
    serializer_class = AttendanceSessionSerializer
    filterset_fields = ["school", "direction", "date", "status"]

    def perform_create(self, serializer):
        session = serializer.save(
            created_by=self.request.user, opened_by=self.request.user
        )
        session.generate_lines()

    @action(detail=True, methods=["post"], url_path="mark-all-present")
    def mark_all_present(self, request, pk=None):
        """POST /attendance/sessions/{id}/mark-all-present/"""
        session = self.get_object()
        if session.is_locked:
            return Response(
                {"detail": "La séance est validée."},
                status=status.HTTP_409_CONFLICT,
            )
        updated = session.lines.filter(status=AttendanceLine.Status.ABSENT).update(
            status=AttendanceLine.Status.PRESENT
        )
        return Response({"updated": updated})

    @action(detail=True, methods=["post"])
    def validate(self, request, pk=None):
        """POST /attendance/sessions/{id}/validate/"""
        session = self.get_object()
        session.validate(request.user)
        return Response({"status": session.status})

    @action(detail=True, methods=["post"])
    def unlock(self, request, pk=None):
        """POST /attendance/sessions/{id}/unlock/ (Directeur)."""
        session = self.get_object()
        session.unlock(request.user)
        return Response({"status": session.status})


class AttendanceLineViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    allowed_roles = {"promoter", "director", "supervisor"}
    school_lookup = "session__school"
    """Mises à jour groupées des lignes ; bloquées sur les séances validées par le modèle."""

    queryset = AttendanceLine.objects.all().select_related("session", "staff")
    serializer_class = AttendanceLineSerializer
    filterset_fields = ["session", "staff", "status"]

    def perform_update(self, serializer):
        serializer.save()


class AttendanceCorrectionViewSet(
    SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet
):
    allowed_roles = {"promoter", "director", "supervisor"}
    school_lookup = "line__session__school"
    queryset = AttendanceCorrection.objects.all().select_related("line")
    serializer_class = AttendanceCorrectionSerializer
    filterset_fields = ["line"]

    def perform_create(self, serializer):
        correction = serializer.save(corrected_by=self.request.user)
        line = correction.line
        line.status = correction.new_status
        line.save(update_fields=["status"])


class AttendanceReportView(APIView):
    """Feuille de présence calculée (journalière, hebdomadaire, mensuelle).

    GET /attendance/reports/?group_by=day|week|month&from=&to=&staff=&direction=
    """

    permission_classes = [
        permissions.IsAuthenticated,
        RolePermission,
    ]
    allowed_roles = {"promoter", "director", "supervisor"}

    def _school_scoped_lines(self, request):
        lines = AttendanceLine.objects.all()
        user = request.user
        if user.is_superuser or getattr(user, "role", None) == "cga_admin":
            return lines
        from core.views import accessible_school_ids

        school_ids = accessible_school_ids(user)
        if school_ids is None:
            return lines
        return lines.filter(session__school_id__in=school_ids)

    @extend_schema(
        operation_id="attendance_report",
        responses=AttendancePeriodSheetSerializer(many=True),
    )
    def get(self, request):
        group_by = request.query_params.get("group_by", AttendancePeriod.DAY)
        if group_by not in AttendancePeriod.values:
            return Response(
                {"detail": "group_by doit être 'day', 'week' ou 'month'."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        kwargs = {
            "period": group_by,
            "period_start": request.query_params.get("from") or None,
            "period_end": request.query_params.get("to") or None,
            "staff": request.query_params.get("staff") or None,
            "direction": request.query_params.get("direction") or None,
        }
        lines = self._school_scoped_lines(request)
        if request.query_params.get("school_year"):
            lines = lines.filter(
                session__school_year_id=request.query_params["school_year"]
            )
        report = build_attendance_report(lines, **kwargs)
        serializer = AttendancePeriodSheetSerializer(report, many=True)
        return Response(serializer.data)
