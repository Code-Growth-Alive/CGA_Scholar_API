from rest_framework import serializers

from .models import SyncBatch, SyncChange, SyncDevice, SyncInboundRecord


class SyncChangeOutputSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyncChange
        fields = [
            "id", "entity", "entity_id", "operation", "revision",
            "payload", "client_uuid", "created_at",
        ]


class SyncDeviceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyncDevice
        fields = ["id", "device_id", "label", "user", "last_seen_at"]
        read_only_fields = ["user", "last_seen_at"]


class SyncInboundRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = SyncInboundRecord
        fields = ["client_uuid", "entity", "status", "entity_id", "detail"]


class SyncBatchSerializer(serializers.ModelSerializer):
    records = SyncInboundRecordSerializer(many=True, read_only=True)

    class Meta:
        model = SyncBatch
        fields = ["id", "batch_id", "status", "summary", "created_at", "records"]
