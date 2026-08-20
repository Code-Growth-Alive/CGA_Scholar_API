from rest_framework import serializers

from .models import Teacher, TeacherAssignment, AttendanceSession, TeacherAttendance


class TeacherSerializer(serializers.ModelSerializer):
    full_name = serializers.CharField(source="user.get_full_name", read_only=True)
    user_email = serializers.CharField(source="user.email", read_only=True)

    class Meta:
        model = Teacher
        fields = [
            "id", "user", "full_name", "user_email", "matricule",
            "phone", "school", "hire_date", "is_active", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class TeacherAssignmentSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source="teacher.__str__", read_only=True)
    class_name = serializers.CharField(source="school_class.__str__", read_only=True)

    class Meta:
        model = TeacherAssignment
        fields = [
            "id", "teacher", "teacher_name", "school_class", "class_name",
            "subject", "school_year",
        ]
        read_only_fields = ["id"]


class TeacherAttendanceSerializer(serializers.ModelSerializer):
    teacher_name = serializers.CharField(source="teacher.__str__", read_only=True)

    class Meta:
        model = TeacherAttendance
        fields = [
            "id", "session", "teacher", "teacher_name", "status",
            "arrival_time", "notes", "recorded_by", "recorded_at",
        ]
        read_only_fields = ["id", "recorded_by", "recorded_at"]


class AttendanceSessionSerializer(serializers.ModelSerializer):
    attendances = TeacherAttendanceSerializer(many=True, read_only=True)
    created_by_name = serializers.CharField(source="created_by.get_full_name", read_only=True)

    class Meta:
        model = AttendanceSession
        fields = [
            "id", "school", "school_year", "date", "created_by",
            "created_by_name", "is_closed", "attendances", "created_at",
        ]
        read_only_fields = ["id", "created_by", "created_at"]


class BulkAttendanceSerializer(serializers.Serializer):
    """Serializer pour l'enregistrement en lot des présences."""

    attendances = TeacherAttendanceSerializer(many=True)

    def validate_attendances(self, value):
        if not value:
            raise serializers.ValidationError("Aucun pointage fourni.")
        return value
