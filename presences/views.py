from django.db.models import Count, Q
from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response

from .models import Teacher, TeacherAssignment, AttendanceSession, TeacherAttendance
from .serializers import (
    TeacherSerializer,
    TeacherAssignmentSerializer,
    AttendanceSessionSerializer,
    TeacherAttendanceSerializer,
    BulkAttendanceSerializer,
)
from users.permissions import IsProviseurOrAbove


class TeacherViewSet(viewsets.ModelViewSet):
    """CRUD des enseignants."""

    queryset = Teacher.objects.select_related("user", "school").all()
    serializer_class = TeacherSerializer
    search_fields = ["matricule", "user__first_name", "user__last_name"]
    filterset_fields = ["school", "is_active"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsProviseurOrAbove()]


class TeacherAssignmentViewSet(viewsets.ModelViewSet):
    """CRUD des affectations enseignant ↔ classe."""

    queryset = TeacherAssignment.objects.select_related(
        "teacher", "school_class", "school_year"
    ).all()
    serializer_class = TeacherAssignmentSerializer
    filterset_fields = ["teacher", "school_year", "school_class"]

    def get_permissions(self):
        if self.action in ("list", "retrieve"):
            return [permissions.IsAuthenticated()]
        return [IsProviseurOrAbove()]


class AttendanceSessionViewSet(viewsets.ModelViewSet):
    """
    Sessions de présence.
    Le proviseur crée la session du jour et enregistre les pointages.
    """

    queryset = AttendanceSession.objects.select_related(
        "school", "school_year", "created_by"
    ).prefetch_related("attendances__teacher__user").all()
    serializer_class = AttendanceSessionSerializer
    filterset_fields = ["school", "date", "is_closed"]

    def get_permissions(self):
        return [IsProviseurOrAbove()]

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)

    @action(detail=True, methods=["post"])
    def close(self, request, pk=None):
        """Clôturer une session pour empêcher les modifications."""
        session = self.get_object()
        if session.is_closed:
            return Response(
                {"detail": "Cette session est déjà clôturée."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        session.close()
        return Response({"detail": "Session clôturée."})

    @action(detail=True, methods=["post"])
    def record_attendances(self, request, pk=None):
        """Enregistrer les pointages en lot pour une session."""
        session = self.get_object()

        if session.is_closed:
            return Response(
                {"detail": "Cette session est clôturée. Aucune modification possible."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        serializer = BulkAttendanceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        created = []
        for att_data in serializer.validated_data["attendances"]:
            att_data["session"] = session.pk
            att_data["recorded_by"] = request.user.pk

            att_serializer = TeacherAttendanceSerializer(data=att_data)
            att_serializer.is_valid(raise_exception=True)

            obj, _ = TeacherAttendance.objects.update_or_create(
                session=session,
                teacher=att_data["teacher"],
                defaults={
                    "status": att_data["status"],
                    "arrival_time": att_data.get("arrival_time"),
                    "notes": att_data.get("notes", ""),
                    "recorded_by": request.user,
                },
            )
            created.append(TeacherAttendanceSerializer(obj).data)

        return Response(created, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["get"])
    def daily(self, request):
        """Retourne la session du jour pour une école donnée."""
        school_id = request.query_params.get("school")
        if not school_id:
            return Response(
                {"detail": "Le paramètre 'school' est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        from django.utils import timezone

        today = timezone.now().date()
        session = AttendanceSession.objects.filter(
            school_id=school_id, date=today
        ).first()

        if not session:
            return Response(
                {"detail": "Aucune session pour aujourd'hui."},
                status=status.HTTP_404_NOT_FOUND,
            )

        return Response(AttendanceSessionSerializer(session).data)


class TeacherAttendanceViewSet(viewsets.ReadOnlyModelViewSet):
    """Consultation des pointages (lecture seule)."""

    queryset = TeacherAttendance.objects.select_related(
        "session", "teacher__user", "recorded_by"
    ).all()
    serializer_class = TeacherAttendanceSerializer
    filterset_fields = ["session", "teacher", "status"]

    def get_permissions(self):
        return [IsProviseurOrAbove()]


class PresenceReportViewSet(viewsets.ViewSet):
    """Rapports et statistiques de présence."""

    permission_classes = [IsProviseurOrAbove]

    @action(detail=False, methods=["get"])
    def stats(self, request):
        """
        Statistiques de présence sur une période.
        Params: school, date_start, date_end, teacher
        """
        from django.db.models import Count, Q
        from django.utils import timezone
        import datetime

        school_id = request.query_params.get("school")
        if not school_id:
            return Response(
                {"detail": "Le paramètre 'school' est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        date_start = request.query_params.get("date_start")
        date_end = request.query_params.get("date_end")
        teacher_id = request.query_params.get("teacher")

        today = timezone.now().date()
        start = (
            datetime.date.fromisoformat(date_start)
            if date_start
            else today - datetime.timedelta(days=30)
        )
        end = datetime.date.fromisoformat(date_end) if date_end else today

        sessions = AttendanceSession.objects.filter(
            school_id=school_id,
            date__gte=start,
            date__lte=end,
        )

        attendances = TeacherAttendance.objects.filter(
            session__in=sessions,
        )
        if teacher_id:
            attendances = attendances.filter(teacher_id=teacher_id)

        stats = attendances.aggregate(
            total=Count("id"),
            presents=Count("id", filter=Q(status="present")),
            absents=Count("id", filter=Q(status="absent")),
            retards=Count("id", filter=Q(status="retard")),
        )

        total = stats["total"] or 0
        stats["presence_rate"] = (
            round((stats["presents"] / total * 100), 1) if total > 0 else 0
        )
        stats["period"] = {"start": start, "end": end}

        return Response(stats)

    @action(detail=False, methods=["get"])
    def teacher(self, request):
        """
        Rapport de présence par enseignant.
        Params: teacher (required), date_start, date_end
        """
        from django.db.models import Count, Q
        from django.utils import timezone
        import datetime

        teacher_id = request.query_params.get("teacher")
        if not teacher_id:
            return Response(
                {"detail": "Le paramètre 'teacher' est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        date_start = request.query_params.get("date_start")
        date_end = request.query_params.get("date_end")

        today = timezone.now().date()
        start = (
            datetime.date.fromisoformat(date_start)
            if date_start
            else today - datetime.timedelta(days=30)
        )
        end = datetime.date.fromisoformat(date_end) if date_end else today

        attendances = TeacherAttendance.objects.filter(
            teacher_id=teacher_id,
            session__date__gte=start,
            session__date__lte=end,
        )

        stats = attendances.aggregate(
            total=Count("id"),
            presents=Count("id", filter=Q(status="present")),
            absents=Count("id", filter=Q(status="absent")),
            retards=Count("id", filter=Q(status="retard")),
        )

        total = stats["total"] or 0
        stats["presence_rate"] = (
            round((stats["presents"] / total * 100), 1) if total > 0 else 0
        )
        stats["period"] = {"start": start, "end": end}

        return Response(stats)
