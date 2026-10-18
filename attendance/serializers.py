from rest_framework import serializers

from .models import AttendanceCorrection, AttendanceLine, AttendanceSession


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


class AttendanceCorrectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = AttendanceCorrection
        fields = [
            "id", "line", "old_status", "new_status", "reason",
            "corrected_by", "corrected_at",
        ]
