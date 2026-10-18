from rest_framework import permissions, viewsets

from .models import AuditLog
from .serializers import AuditLogSerializer


class CreatedByMixin:
    """Renseigne created_by avec l'utilisateur de la requête à la création."""

    def perform_create(self, serializer):
        serializer.save(created_by=self.request.user)


class AuditLogViewSet(viewsets.ReadOnlyModelViewSet):
    """Piste d'audit immuable. Lecture seule (contrôle admin/promoteur ajouté avec les permissions)."""

    queryset = AuditLog.objects.all()
    serializer_class = AuditLogSerializer
    permission_classes = [permissions.IsAuthenticated]
    filterset_fields = ["action", "entity", "entity_id", "user"]
    ordering_fields = ["timestamp"]
    ordering = ["-timestamp"]
