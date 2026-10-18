from rest_framework import permissions, viewsets

from .models import AuditLog
from .serializers import AuditLogSerializer


class CreatedByMixin:
    """Stamp created_by with the request user on create."""

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Immutable audit trail. Read-only (admin/promoter gate added with permissions)."""

    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["action", "entity", "entity_id", "user"]
    ordering_fields = ["timestamp"]
    ordering = ["-timestamp"]
