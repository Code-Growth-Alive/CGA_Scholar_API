from rest_framework import serializers

from .models import BulkImportJob, BulkImportRow


class BulkImportRowSerializer(serializers.ModelSerializer):
    class Meta:
        model = BulkImportRow
        fields = ["id", "row_number", "raw", "normalized", "errors", "status", "entity_id"]


class BulkImportJobSerializer(serializers.ModelSerializer):
    rows = BulkImportRowSerializer(many=True, read_only=True)

    class Meta:
        model = BulkImportJob
        fields = [
            "id", "kind", "filename", "status", "summary",
            "created_at", "updated_at", "rows",
        ]
