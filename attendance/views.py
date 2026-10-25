import base64
import json
import logging

from django.conf import settings
from django.db import transaction
from django.utils import timezone
from rest_framework import status, viewsets
from rest_framework.decorators import action
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView

from academic.models import Staff
from core.views import CreatedByMixin
from fingerprint_reader.exceptions import BackendUnavailable, BiometricError
from fingerprint_reader.matching import BiometricMatcher, hash_image

from .models import (
    AttendanceCorrection,
    AttendanceLine,
    AttendancePeriod,
    AttendanceSession,
    FingerprintTemplate,
    build_attendance_report,
)
from .permissions import IsSchoolAdmin
from .tenancy import is_superadmin, scope_to_user_schools, user_school_ids

from .serializers import (
    AttendanceCorrectionSerializer,
    AttendanceLineSerializer,
    AttendancePeriodSheetSerializer,
    AttendanceSessionSerializer,
    FingerprintTemplateSerializer,
)

logger = logging.getLogger(__name__)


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
    """Gestion des gabarits et opérations biométriques.

    - Lecture/matching : authentifié, limité à son école.
    - Création/modification/enrôlement/diagnostic : administrateur d'école.
    - `template_data` n'est jamais renvoyé par l'API (write-only).
    """

    queryset = FingerprintTemplate.objects.all().select_related("staff", "school")
    serializer_class = FingerprintTemplateSerializer
    filterset_fields = ["school", "staff", "algorithm", "is_active", "is_primary"]
    permission_classes = [IsAuthenticated]
    THROTTLE_SCOPES = {
        "extract": "biometric_extract",
        "match": "biometric_match",
        "clock_in": "biometric_clock_in",
        "enroll": "biometric_enroll",
    }

    def get_permissions(self):
        if self.action in {
            "create", "update", "partial_update", "destroy", "enroll", "diagnostics"
        }:
            return [IsSchoolAdmin()]
        return [IsAuthenticated()]

    def get_throttles(self):
        scope = self.THROTTLE_SCOPES.get(self.action)
        if not scope:
            return []
        self.throttle_scope = scope
        return [ScopedRateThrottle()]

    def get_queryset(self):
        return scope_to_user_schools(super().get_queryset(), self.request.user)

    @staticmethod
    def _is_superadmin(user):
        return is_superadmin(user)

    def perform_create(self, serializer):
        serializer.save(enrolled_by=self.request.user, created_by=self.request.user)

    @staticmethod
    def _image_bytes(value):
        if value is None:
            return None
        if hasattr(value, "read"):
            return value.read()
        if isinstance(value, str):
            if value.startswith("data:"):
                value = value.split(",", 1)[-1]
            try:
                return base64.b64decode(value, validate=True)
            except Exception:
                return None
        return None

    def _request_image(self, request):
        candidates = [
            request.FILES.get("image"),
            request.data.get("image"),
            request.data.get("image_data"),
        ]
        for candidate in candidates:
            data = self._image_bytes(candidate)
            if data:
                return data
        return None

    def _probe(self, request, matcher):
        probe = request.data.get("probe") or request.data.get("template")
        if probe:
            if hasattr(probe, "read"):
                probe = probe.read()
            if isinstance(probe, str):
                try:
                    return json.loads(probe)
                except Exception:
                    pass
            return probe
        image = self._request_image(request)
        if image:
            return matcher.extract(image)["template"]
        return None

    def _gallery(self):
        gallery = []
        for template in self.get_queryset().filter(
            is_active=True, staff__is_active=True
        ):
            try:
                data = template.decrypted_template_data
            except Exception as exc:
                logger.warning("Gabarit %s illisible: %s", template.pk, exc)
                continue
            gallery.append(
                {
                    "id": template.id,
                    "staff_id": template.staff_id,
                    "template_data": data,
                }
            )
        return gallery

    @staticmethod
    def _error(exc):
        if isinstance(exc, BackendUnavailable):
            return Response(
                {"detail": str(exc)}, status=status.HTTP_503_SERVICE_UNAVAILABLE
            )
        if isinstance(exc, BiometricError):
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)
        logger.exception("Erreur biométrique inattendue")
        return Response(
            {"detail": "Erreur interne du module biométrique."},
            status=status.HTTP_500_INTERNAL_SERVER_ERROR,
        )

    @action(detail=False, methods=["post"], url_path="extract")
    def extract(self, request):
        """POST /attendance/fingerprints/extract/ — extrait un gabarit d'une image."""
        image = self._request_image(request)
        if not image:
            return Response(
                {"detail": "Aucune image fournie."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        try:
            return Response(BiometricMatcher().extract(image))
        except BiometricError as exc:
            return self._error(exc)

    @action(detail=False, methods=["post"], url_path="enroll")
    def enroll(self, request):
        """POST /attendance/fingerprints/enroll/ — enrôle une empreinte (admin)."""
        staff_id = request.data.get("staff") or request.data.get("staff_id")
        image = self._request_image(request)
        if not staff_id:
            return Response(
                {"detail": "Le champ staff est requis."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        if not image:
            return Response(
                {"detail": "Aucune image fournie."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        staff_qs = Staff.objects.select_related("school")
        if not self._is_superadmin(request.user):
            staff_qs = staff_qs.filter(school_id__in=user_school_ids(request.user))
        try:
            staff = staff_qs.get(pk=staff_id)
        except (Staff.DoesNotExist, ValueError, TypeError):
            return Response(
                {"detail": "Personnel introuvable dans votre école."},
                status=status.HTTP_404_NOT_FOUND,
            )

        try:
            result = BiometricMatcher().extract(image)
        except BiometricError as exc:
            return self._error(exc)

        min_quality = int(getattr(settings, "BIOMETRIC_MIN_QUALITY", 35))
        if result.get("quality") is not None and result["quality"] < min_quality:
            return Response(
                {
                    "detail": f"Qualité insuffisante ({result['quality']}/{min_quality}).",
                    "quality": result["quality"],
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        algorithm = result.get("algorithm", FingerprintTemplate.Algorithm.OTHER)
        if algorithm == "NBIS":
            algorithm = FingerprintTemplate.Algorithm.MINDTCT
        if algorithm not in FingerprintTemplate.Algorithm.values:
            algorithm = FingerprintTemplate.Algorithm.OTHER
        is_primary = bool(request.data.get("is_primary", True))

        with transaction.atomic():
            if is_primary:
                FingerprintTemplate.objects.filter(
                    staff=staff, is_primary=True
                ).update(is_primary=False)
            template = FingerprintTemplate.objects.create(
                school=staff.school,
                staff=staff,
                template_data=result["template_data"],
                image_hash=hash_image(image),
                algorithm=algorithm,
                quality=result.get("quality"),
                minutiae_count=result.get("minutiae_count"),
                is_primary=is_primary,
                enrolled_by=request.user,
                created_by=request.user,
            )

        template.sync_user_biometric()
        data = self.get_serializer(template).data
        data["backend"] = result.get("algorithm")
        return Response(data, status=status.HTTP_201_CREATED)

    @action(detail=False, methods=["post"], url_path="match")
    def match(self, request):
        """POST /attendance/fingerprints/match/ — identifie un enseignant."""
        matcher = BiometricMatcher()
        try:
            probe = self._probe(request, matcher)
        except BiometricError as exc:
            return self._error(exc)
        if not probe:
            return Response(
                {"detail": "Sonde ou image non fournie."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = matcher.match(probe, self._gallery())
        if result.get("match") and result.get("staff_id"):
            staff_qs = Staff.objects.select_related("school")
            if not self._is_superadmin(request.user):
                staff_qs = staff_qs.filter(
                    school_id__in=user_school_ids(request.user)
                )
            staff = staff_qs.filter(pk=result["staff_id"]).first()
            if staff:
                result["staff"] = {
                    "id": staff.id,
                    "name": str(staff),
                    "employee_number": getattr(staff, "employee_number", None),
                }
        return Response(result)

    @action(detail=False, methods=["post"], url_path="clock-in")
    def clock_in(self, request):
        """POST /attendance/fingerprints/clock-in/ — pointe avec une empreinte."""
        matcher = BiometricMatcher()
        try:
            probe = self._probe(request, matcher)
        except BiometricError as exc:
            return self._error(exc)
        if not probe:
            return Response(
                {"detail": "Sonde ou image non fournie."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        result = matcher.match(probe, self._gallery())
        if not result.get("match") or not result.get("staff_id"):
            return Response(
                {"detail": "Aucune correspondance trouvée."},
                status=status.HTTP_404_NOT_FOUND,
            )

        staff_qs = Staff.objects.select_related("school")
        if not self._is_superadmin(request.user):
            staff_qs = staff_qs.filter(school_id__in=user_school_ids(request.user))
        try:
            staff = staff_qs.get(pk=result["staff_id"])
        except Staff.DoesNotExist:
            return Response(
                {"detail": "Personnel introuvable."},
                status=status.HTTP_404_NOT_FOUND,
            )

        today = timezone.localdate()
        sessions = AttendanceSession.objects.filter(
            school_id=staff.school_id,
            date=today,
            status=AttendanceSession.Status.OPEN,
        )
        if staff.direction_id:
            sessions = sessions.filter(direction_id=staff.direction_id)
        session = sessions.order_by("id").first()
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

        return Response(
            {
                "staff_id": staff.id,
                "staff": str(staff),
                "session": session.id,
                "status": line.status,
                "created": created,
                "score": result.get("score"),
                "backend": result.get("backend"),
            }
        )

    @action(detail=False, methods=["get"], url_path="diagnostics")
    def diagnostics(self, request):
        """GET /attendance/fingerprints/diagnostics/ — état des moteurs (admin)."""
        return Response(BiometricMatcher().describe())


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
