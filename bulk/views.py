from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status, views
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.parsers import FormParser, MultiPartParser
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.views import RolePermission, accessible_school_ids

from .models import BulkImportJob
from .serializers import BulkImportJobSerializer
from .services import commit_import, create_preview, parse_csv, recalculate_summary, validate_row


class BulkPermission(RolePermission):
    allowed_roles = {"cga_admin", "promoter", "director", "accountant"}


class BulkAPIView(views.APIView):
    permission_classes = [IsAuthenticated, BulkPermission]

    def _school_id(self, request):
        accessible = accessible_school_ids(request.user)
        if accessible is None:
            return int(request.data.get("school") or request.query_params.get("school") or 0)
        if not accessible:
            raise PermissionDenied("Aucun établissement associé à ce compte.")
        if len(accessible) == 1:
            return next(iter(accessible))
        requested = request.query_params.get("school") or request.data.get("school")
        if requested and str(requested).isdigit() and int(requested) in accessible:
            return int(requested)
        raise ValidationError({"school": "Précisez un établissement autorisé."})

    def _job(self, school_id, pk):
        job = BulkImportJob.objects.filter(pk=pk, school_id=school_id).first()
        if job is None:
            raise ValidationError({"detail": "Import introuvable."})
        return job


class ImportListView(BulkAPIView):
    parser_classes = [MultiPartParser, FormParser]

    @extend_schema(
        operation_id="bulk_imports_list",
        responses=BulkImportJobSerializer(many=True),
    )
    def get(self, request):
        school_id = self._school_id(request)
        jobs = BulkImportJob.objects.filter(school_id=school_id).order_by("-created_at")[:50]
        return Response(BulkImportJobSerializer(jobs, many=True).data)

    @extend_schema(
        operation_id="bulk_imports_create",
        request=inline_serializer(
            name="BulkImportRequest",
            fields={
                "kind": serializers.ChoiceField(choices=BulkImportJob.Kind.choices),
                "file": serializers.FileField(),
                "school": serializers.IntegerField(required=False),
            },
        ),
        responses=BulkImportJobSerializer,
    )
    def post(self, request):
        school_id = self._school_id(request)
        if not school_id:
            raise ValidationError(
                {"school": "L'administrateur doit préciser l'établissement."}
            )
        kind = request.data.get("kind")
        if kind not in BulkImportJob.Kind.values:
            raise ValidationError({"kind": "Type d'import invalide."})
        uploaded = request.FILES.get("file")
        if uploaded is None:
            raise ValidationError({"file": "Fichier CSV requis."})
        rows = parse_csv(uploaded)
        job = BulkImportJob.objects.create(
            school_id=school_id,
            kind=kind,
            filename=uploaded.name[:255],
            status=BulkImportJob.Status.VALIDATED,
        )
        create_preview(job, rows, request.user)
        return Response(
            BulkImportJobSerializer(job).data, status=status.HTTP_201_CREATED
        )


class ImportDetailView(BulkAPIView):
    @extend_schema(
        operation_id="bulk_imports_detail",
        responses=BulkImportJobSerializer,
    )
    def get(self, request, pk):
        job = self._job(self._school_id(request), pk)
        return Response(BulkImportJobSerializer(job).data)


class CommitView(BulkAPIView):
    @extend_schema(
        operation_id="bulk_imports_commit",
        request=OpenApiTypes.OBJECT,
        responses=BulkImportJobSerializer,
    )
    def post(self, request, pk):
        job = self._job(self._school_id(request), pk)
        job = commit_import(job, request.user)
        return Response(BulkImportJobSerializer(job).data)


class RowCorrectionView(BulkAPIView):
    @extend_schema(
        operation_id="bulk_imports_row_correction",
        request=OpenApiTypes.OBJECT,
        responses=BulkImportJobSerializer,
    )
    def patch(self, request, pk, row_number):
        job = self._job(self._school_id(request), pk)
        row = job.rows.filter(row_number=row_number).first()
        if row is None:
            raise ValidationError({"detail": "Ligne introuvable."})
        if row.status == "IMPORTED":
            raise ValidationError({"detail": "Une ligne importée ne peut plus être corrigée."})
        merged = dict(row.raw)
        merged.update(request.data)
        normalized, errors = validate_row(job, merged, request.user)
        row.raw = merged
        row.normalized = normalized
        row.errors = errors
        row.status = "ERROR" if errors else "VALID"
        row.save(update_fields=["raw", "normalized", "errors", "status"])
        recalculate_summary(job)
        return Response(BulkImportJobSerializer(job).data)
