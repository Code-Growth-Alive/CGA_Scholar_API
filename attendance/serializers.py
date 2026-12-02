from rest_framework import serializers

from .models import AttendanceCorrection, AttendanceLine, AttendanceSession
from core.validation import validate_school_year_open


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
        read_only_fields = ["status", "opened_by", "validated_at", "validated_by"]

    def validate(self, attrs):
        validate_school_year_open(
            attrs.get("school_year") or getattr(self.instance, "school_year", None)
        )
        return attrs


class AttendanceCorrectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceCorrection
        fields = [
            "id", "line", "old_status", "new_status", "reason",
            "corrected_by", "corrected_at",
        ]
        read_only_fields = ["old_status", "corrected_by", "corrected_at"]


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
