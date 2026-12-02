from django.core.exceptions import ValidationError as DjangoValidationError
from drf_spectacular.utils import extend_schema
from rest_framework import permissions, serializers, status, viewsets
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
    """Séances journalières de présence du personnel, par direction.

    Le proviseur ouvre, pointe et verrouille (``validate``) la séance ;
    après verrouillage, seules les corrections tracées sont possibles.
    """

    permission_scope = "attendance"
    action_permissions = {
        "validate": "attendance.lock",
        "unlock": "attendance.lock",
        "mark_all_present": "attendance.manage",
    }
    direction_lookup = "direction"
    school_year_lookup = "school_year"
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
        """POST /attendance/sessions/{id}/validate/ — verrouille la séance du jour (proviseur)."""
        session = self.get_object()
        try:
            session.validate(request.user)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages}, status=status.HTTP_409_CONFLICT)
        self._audit("lock", session)
        return Response({"status": session.status})

    @action(detail=True, methods=["post"])
    def unlock(self, request, pk=None):
        """POST /attendance/sessions/{id}/unlock/ — déverrouille (proviseur)."""
        session = self.get_object()
        try:
            session.unlock(request.user)
        except DjangoValidationError as exc:
            return Response({"detail": exc.messages}, status=status.HTTP_409_CONFLICT)
        self._audit("unlock", session)
        return Response({"status": session.status})


class AttendanceLineViewSet(SchoolScopedViewSetMixin, viewsets.ModelViewSet):
    """Mises à jour des lignes ; bloquées sur les séances validées (verrouillées)."""

    permission_scope = "attendance"
    school_lookup = "session__school"
    direction_lookup = "session__direction"

    queryset = AttendanceLine.objects.all().select_related("session", "staff")
    serializer_class = AttendanceLineSerializer
    filterset_fields = ["session", "staff", "status"]

    def perform_update(self, serializer):
        if serializer.instance.session.is_locked:
            raise serializers.ValidationError(
                {"detail": "La séance est verrouillée ; enregistrez une correction de présence."}
            )
        serializer.save()


class AttendanceCorrectionViewSet(
    SchoolScopedViewSetMixin, CreatedByMixin, viewsets.ModelViewSet
):
    """Corrections tracées des présences (Directeur dans sa direction, Proviseur)."""

    http_method_names = ["get", "post", "head", "options"]
    permission_scope = "attendance"
    action_permissions = {"create": "attendance.correct"}
    school_lookup = "line__session__school"
    direction_lookup = "line__session__direction"
    queryset = AttendanceCorrection.objects.all().select_related("line")
    serializer_class = AttendanceCorrectionSerializer
    filterset_fields = ["line"]

    def perform_create(self, serializer):
        line = serializer.validated_data["line"]
        correction = serializer.save(
            corrected_by=self.request.user,
            created_by=self.request.user,
            old_status=line.status,
        )
        line.status = correction.new_status
        line.save(update_fields=["status"])
        self._audit("create", correction)


class AttendanceReportView(APIView):
    """Feuille de présence calculée (journalière, hebdomadaire, mensuelle).

    GET /attendance/reports/?group_by=day|week|month&from=&to=&staff=&direction=
    """

    permission_classes = [
        permissions.IsAuthenticated,
        RolePermission,
    ]
    required_permissions = "attendance.view"

    def _school_scoped_lines(self, request):
        from core.rbac import scoped_direction_id
        from core.views import accessible_school_ids

        lines = AttendanceLine.objects.all()
        school_ids = accessible_school_ids(request.user)
        if school_ids is not None:
            lines = lines.filter(session__school_id__in=school_ids)
        direction_id = scoped_direction_id(request)
        if direction_id is not None:
            lines = lines.filter(session__direction_id=direction_id)
        return lines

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
