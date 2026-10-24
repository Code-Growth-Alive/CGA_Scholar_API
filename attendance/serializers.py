from rest_framework import serializers

from .models import AttendanceCorrection, AttendanceLine, AttendanceSession, FingerprintTemplate


class AttendanceLineSerializer(serializers.ModelSerializer):
    staff_name = serializers.CharField(source="staff.__str__", read_only=True)

    class Meta:
        model = AttendanceLine
        fields = [
            "id", "session", "staff", "staff_name", "status",
            "arrival_time", "reason",
        ]


class AttendanceSessionSerializer(serializers.ModelSerializer):
    lines = AttendanceLineSerializer(many=True, read_only=True)

    class Meta:
        model = AttendanceSession
        fields = [
            "id", "school", "direction", "school_year", "date", "status",
            "opened_by", "validated_at", "validated_by", "holiday_override",
            "lines", "created_at", "updated_at",
        ]


class FingerprintTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FingerprintTemplate
        fields = [
            "id", "staff", "template_data", "image_hash", "algorithm",
            "quality", "minutiae_count", "is_active", "is_primary",
            "enrolled_by", "enrolled_at", "school",
        ]
        read_only_fields = ["enrolled_by", "enrolled_at"]

    def create(self, validated_data):
        instance = super().create(validated_data)
        self._sync_user_biometric(instance)
        return instance

    def update(self, instance, validated_data):
        instance = super().update(instance, validated_data)
        self._sync_user_biometric(instance)
        return instance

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


class AttendanceCorrectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceCorrection
        fields = [
            "id", "line", "old_status", "new_status", "reason",
            "corrected_by", "corrected_at",
        ]


class AttendanceStaffSummarySerializer(serializers.Serializer):
    staff = serializers.IntegerField()
    staff_name = serializers.CharField()
    present = serializers.IntegerField()
    absent = serializers.IntegerField()
    late = serializers.IntegerField()
    total = serializers.IntegerField()
    rate = serializers.FloatField()


class AttendancePeriodSheetSerializer(serializers.Serializer):
    period = serializers.CharField()
    start_date = serializers.DateField()
    end_date = serializers.DateField()
    staff = AttendanceStaffSummarySerializer(many=True)
