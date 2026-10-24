from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.views import APIView

from core.views import CreatedByMixin

from fingerprint_reader.matching import BiometricMatcher

from .models import (
    AttendanceCorrection,
    AttendanceLine,
    AttendancePeriod,
    AttendanceSession,
    FingerprintTemplate,
    build_attendance_report,
)
from .serializers import (
    AttendanceCorrectionSerializer,
    AttendanceLineSerializer,
    AttendancePeriodSheetSerializer,
    AttendanceSessionSerializer,
    FingerprintTemplateSerializer,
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


class FingerprintTemplateViewSet(CreatedByMixin, viewsets.ModelViewSet):
    queryset = FingerprintTemplate.objects.all().select_related("staff", "school")
    serializer_class = FingerprintTemplateSerializer
    filterset_fields = ["school", "staff", "algorithm", "is_active", "is_primary"]

    def perform_create(self, serializer):
        instance = serializer.save(enrolled_by=self.request.user)
        self._sync_user_biometric(instance)

    def perform_update(self, serializer):
        instance = serializer.save()
        self._sync_user_biometric(instance)

    def _sync_user_biometric(self, instance):
        try:
            user = instance.staff
            if not user:
                return
            data = {
                "template_id": instance.id,
                "algorithm": instance.algorithm,
                "image_hash": instance.image_hash,
                "quality": instance.quality,
            }
            import json

            user.biometric_data = json.dumps(data)
            user.save(update_fields=["biometric_data"])
        except Exception:
            pass

    @action(detail=False, methods=["post"], url_path="extract")
    def extract(self, request):
        """POST /attendance/fingerprints/extract/ - Extrait les minuties depuis une image."""
        image = request.FILES.get("image") or request.data.get("image")
        image_data = None
        if image and hasattr(image, "read"):
            image_data = image.read()
        elif isinstance(image, str):
            image_data = image.encode("utf-8")
        else:
            image_data = request.data.get("image_data")
            if isinstance(image_data, str):
                image_data = image_data.encode("utf-8")

        if not image_data:
            return Response(
                {"detail": "Aucune image fournie."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        matcher = BiometricMatcher()
        result = matcher.extract(image_data)
        return Response(result)

    @action(detail=False, methods=["post"], url_path="match")
    def match(self, request):
        """POST /attendance/fingerprints/match/ - Identifie un enseignant depuis une empreinte."""
        probe = request.data.get("probe") or request.data.get("template")
        if not probe:
            return Response(
                {"detail": "Sonde non fournie."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if isinstance(probe, str):
            try:
                import json

                probe = json.loads(probe)
            except Exception:
                pass

        qs = FingerprintTemplate.objects.filter(is_active=True).select_related("staff")
        gallery = [
            {"id": t.id, "staff_id": t.staff_id, "template_data": t.template_data}
            for t in qs
        ]

        matcher = BiometricMatcher()
        result = matcher.match(probe, gallery)
        if result.get("match") and result.get("staff_id"):
            staff_id = result["staff_id"]
            try:
                from academic.models import Staff

                staff = Staff.objects.select_related("school").get(pk=staff_id)
                result["staff"] = {"id": staff.id, "name": str(staff), "employee_number": getattr(staff, "employee_number", None)}
            except Exception:
                pass
        return Response(result)

    @action(detail=False, methods=["post"], url_path="clock-in")
    def clock_in(self, request):
        """POST /attendance/fingerprints/clock-in/ - Pointe avec empreinte digitale."""
        probe = request.data.get("probe") or request.data.get("template")
        if not probe:
            return Response(
                {"detail": "Sonde non fournie."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if isinstance(probe, str):
            try:
                import json

                probe = json.loads(probe)
            except Exception:
                pass

        qs = FingerprintTemplate.objects.filter(is_active=True).select_related("staff")
        gallery = [
            {"id": t.id, "staff_id": t.staff_id, "template_data": t.template_data}
            for t in qs
        ]

        matcher = BiometricMatcher()
        result = matcher.match(probe, gallery)
        if not result.get("match") or not result.get("staff_id"):
            return Response(
                {"detail": "Aucune correspondance trouvée."},
                status=status.HTTP_404_NOT_FOUND,
            )

        staff_id = result["staff_id"]
        from academic.models import Staff
        from django.utils import timezone

        try:
            staff = Staff.objects.get(pk=staff_id)
        except Staff.DoesNotExist:
            return Response(
                {"detail": "Personnel introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )

        # Find or create today's session for staff's direction(s)
        today = timezone.localdate()
        from .models import AttendanceSession

        session = AttendanceSession.objects.filter(
            school_id=getattr(staff, "school_id", None),
            date=today,
            status=AttendanceSession.Status.OPEN,
        ).first()

        if not session:
            # Try to find any open session today for school's directions
            session = AttendanceSession.objects.filter(
                school_id=getattr(staff, "school_id", None),
                date=today,
                status=AttendanceSession.Status.OPEN,
            ).order_by("id").first()

        if not session:
            return Response(
                {"detail": "Aucune séance de présence ouverte aujourd'hui."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        line, created = AttendanceLine.objects.get_or_create(
            session=session,
            staff=staff,
            defaults={"status": AttendanceLine.Status.PRESENT},
        )
        if not created and line.status == AttendanceLine.Status.ABSENT:
            line.status = AttendanceLine.Status.PRESENT
            line.save(update_fields=["status"])

        # Lier au champ biometric_data utilisateur
        try:
            tpl = FingerprintTemplate.objects.filter(staff=staff, is_active=True).order_by("-is_primary", "-enrolled_at").first()
            if tpl:
                import json

                staff.biometric_data = json.dumps({
                    "template_id": tpl.id,
                    "algorithm": tpl.algorithm,
                    "image_hash": tpl.image_hash,
                    "quality": tpl.quality,
                    "source": "attendance_clock_in",
                })
                staff.save(update_fields=["biometric_data"])
        except Exception:
            pass

        return Response(
            {"staff_id": staff_id, "staff": str(staff), "session": session.id, "status": line.status, "created": created}
        )


class AttendanceReportView(APIView):
    """Feuille de présence calculée (journalière, hebdomadaire, mensuelle).

    GET /attendance/reports/?group_by=day|week|month&from=&to=&staff=&direction=
    """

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
        lines = AttendanceLine.objects.all()
        report = build_attendance_report(lines, **kwargs)
        serializer = AttendancePeriodSheetSerializer(report, many=True)
        return Response(serializer.data)
