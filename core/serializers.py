from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers

from .models import ApprovalRequest, AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id", "user", "school", "action", "entity", "entity_id",
            "before", "after", "ip", "timestamp",
        ]


class ApprovalRequestSerializer(serializers.ModelSerializer):
    action_display = serializers.CharField(source="get_action_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    requested_by_name = serializers.SerializerMethodField()
    decided_by_name = serializers.SerializerMethodField()

    class Meta:
        model = ApprovalRequest
        fields = [
            "id", "school", "action", "action_display", "entity", "entity_id",
            "entity_repr", "payload", "reason", "status", "status_display",
            "requested_by", "requested_by_name", "requested_at",
            "decided_by", "decided_by_name", "decided_at", "decision_note", "result",
        ]
        read_only_fields = fields

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_requested_by_name(self, obj):
        user = obj.requested_by
        return (user.get_full_name() or user.username) if user else None

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_decided_by_name(self, obj):
        user = obj.decided_by
        return (user.get_full_name() or user.username) if user else None


class ApprovalDecisionSerializer(serializers.Serializer):
    note = serializers.CharField(required=False, allow_blank=True, max_length=255)
