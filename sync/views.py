from django.db import transaction
from drf_spectacular.utils import extend_schema, inline_serializer
from rest_framework import serializers, status, views
from rest_framework.exceptions import PermissionDenied, ValidationError
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from core.rbac import request_permissions
from core.views import RolePermission, accessible_school_ids

from .models import SyncBatch, SyncChange, SyncDevice
from .serializers import (
    SyncBatchSerializer,
    SyncChangeOutputSerializer,
    SyncDeviceSerializer,
)
from .services import SyncBatchInputSerializer, apply_change


class SyncPermission(RolePermission):
    pass


class SyncAPIView(views.APIView):
    required_permissions = "sync.use"
    permission_classes = [IsAuthenticated, SyncPermission]
    throttle_scope = "sync"

    def _school_id(self, request):
        accessible = accessible_school_ids(request.user)
        if accessible is None:
            requested = request.query_params.get("school") or request.data.get("school")
            if not requested:
                raise ValidationError(
                    {"school": "L'administrateur doit préciser l'établissement."}
                )
            try:
                return int(requested)
            except (TypeError, ValueError):
                raise ValidationError({"school": "Identifiant invalide."})
        if not accessible:
            raise PermissionDenied("Aucun établissement associé à ce compte.")
        if len(accessible) == 1:
            return next(iter(accessible))
        requested = request.query_params.get("school") or request.data.get("school")
        if requested and str(requested).isdigit() and int(requested) in accessible:
            return int(requested)
        raise ValidationError({"school": "Précisez un établissement autorisé."})


class DeviceView(SyncAPIView):
    @extend_schema(
        operation_id="sync_devices_list",
        responses=SyncDeviceSerializer(many=True),
    )
    def get(self, request):
        school_id = self._school_id(request)
        devices = SyncDevice.objects.filter(school_id=school_id).order_by("-last_seen_at")
        return Response(SyncDeviceSerializer(devices, many=True).data)

    @extend_schema(
        operation_id="sync_device_create",
        request=SyncDeviceSerializer,
        responses=SyncDeviceSerializer,
    )
    def post(self, request):
        school_id = self._school_id(request)
        serializer = SyncDeviceSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        device = SyncDevice.objects.create(
            school_id=school_id,
            label=serializer.validated_data["label"],
            user=request.user,
        )
        return Response(SyncDeviceSerializer(device).data, status=status.HTTP_201_CREATED)


class ChangesView(SyncAPIView):
    @extend_schema(
        operation_id="sync_changes",
        responses=inline_serializer(
            name="SyncChangesResponse",
            fields={
                "changes": SyncChangeOutputSerializer(many=True),
                "next_cursor": serializers.IntegerField(),
                "has_more": serializers.BooleanField(),
            },
        ),
    )
    def get(self, request):
        school_id = self._school_id(request)
        try:
            since = int(request.query_params.get("since", 0))
            limit = min(int(request.query_params.get("limit", 200)), 500)
        except (TypeError, ValueError):
            raise ValidationError({"since": "Curseur invalide."})
        queryset = SyncChange.objects.filter(school_id=school_id, id__gt=since)
        entity = request.query_params.get("entity")
        if entity:
            queryset = queryset.filter(entity=entity)
        changes = list(queryset.order_by("id")[:limit])
        last_id = changes[-1].id if changes else since
        return Response(
            {
                "changes": SyncChangeOutputSerializer(changes, many=True).data,
                "next_cursor": last_id,
                "has_more": queryset.filter(id__gt=last_id).exists(),
            }
        )


class StatusView(SyncAPIView):
    @extend_schema(
        operation_id="sync_status",
        responses=inline_serializer(
            name="SyncStatusResponse",
            fields={
                "school": serializers.IntegerField(),
                "last_change_id": serializers.IntegerField(),
                "pending_changes": serializers.IntegerField(),
                "devices": serializers.ListField(child=serializers.DictField()),
            },
        ),
    )
    def get(self, request):
        school_id = self._school_id(request)
        last = (
            SyncChange.objects.filter(school_id=school_id)
            .order_by("-id")
            .values_list("id", flat=True)
            .first()
        )
        devices = SyncDevice.objects.filter(school_id=school_id).values(
            "id", "device_id", "label", "last_seen_at"
        )
        return Response(
            {
                "school": school_id,
                "last_change_id": last or 0,
                "pending_changes": SyncChange.objects.filter(school_id=school_id).count(),
                "devices": list(devices),
            }
        )


class UploadView(SyncAPIView):
    @extend_schema(
        operation_id="sync_upload",
        request=SyncBatchInputSerializer,
        responses=SyncBatchSerializer,
    )
    @transaction.atomic
    def post(self, request):
        school_id = self._school_id(request)
        serializer = SyncBatchInputSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        data = serializer.validated_data

        existing = SyncBatch.objects.filter(
            school_id=school_id, batch_id=data["batch_id"]
        ).first()
        if existing:
            return Response(SyncBatchSerializer(existing).data)

        device = None
        if data.get("device_id"):
            device = SyncDevice.objects.filter(
                school_id=school_id, device_id=data["device_id"]
            ).first()
            if device is None:
                raise ValidationError({"device_id": "Appareil inconnu pour cet établissement."})

        batch = SyncBatch.objects.create(
            school_id=school_id,
            batch_id=data["batch_id"],
            device=device,
            status=SyncBatch.Status.APPLIED,
        )
        counts = {"APPLIED": 0, "CONFLICT": 0, "REJECTED": 0}
        for change in data["changes"]:
            result = apply_change(
                school_id, request.user, change, permissions=request_permissions(request)
            )
            counts[result["status"]] += 1
            batch.records.create(
                client_uuid=change["client_uuid"],
                entity=change["entity"],
                status=result["status"],
                entity_id=result["entity_id"],
                detail=result["detail"],
            )
        if counts["CONFLICT"] or counts["REJECTED"]:
            batch.status = SyncBatch.Status.PARTIAL
        batch.summary = counts
        batch.save(update_fields=["status", "summary", "updated_at"])
        return Response(SyncBatchSerializer(batch).data, status=status.HTTP_201_CREATED)


class BatchHistoryView(SyncAPIView):
    @extend_schema(
        operation_id="sync_batch_history",
        responses=SyncBatchSerializer(many=True),
    )
    def get(self, request):
        school_id = self._school_id(request)
        batches = SyncBatch.objects.filter(school_id=school_id).prefetch_related(
            "records"
        ).order_by("-created_at")[:50]
        return Response(SyncBatchSerializer(batches, many=True).data)
