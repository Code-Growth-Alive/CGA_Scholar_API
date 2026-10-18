from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from core.views import CreatedByMixin

from .models import AttendanceCorrection, AttendanceLine, AttendanceSession
from .serializers import (
    AttendanceCorrectionSerializer,
    AttendanceLineSerializer,
    AttendanceSessionSerializer,
)


class AttendanceSessionViewSet(CreatedByMixin, viewsets.ModelViewSet):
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


class AttendanceLineViewSet(viewsets.ModelViewSet):
    """Mises à jour groupées des lignes ; bloquées sur les séances validées par le modèle."""

    queryset = AttendanceLine.objects.all().select_related("session", "staff")
    serializer_class = AttendanceLineSerializer
    filterset_fields = ["session", "staff", "status"]

    def perform_update(self, serializer):
        serializer.save()


class AttendanceCorrectionViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = AttendanceCorrection.objects.all().select_related("line")
    serializer_class = AttendanceCorrectionSerializer
    filterset_fields = ["line"]

    def perform_create(self, serializer):
        correction = serializer.save(corrected_by=self.request.user)
        line = correction.line
        line.status = correction.new_status
        line.save(update_fields=["status"])
