from rest_framework import serializers

from .models import AuditLog


class AuditLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = AuditLog
        fields = [
            "id", "user", "school", "action", "entity", "entity_id",
            "before", "after", "ip", "timestamp",
        ]
