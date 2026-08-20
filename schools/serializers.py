from rest_framework import serializers

from .models import School, SchoolYear, SchoolClass


class SchoolSerializer(serializers.ModelSerializer):
    years_count = serializers.SerializerMethodField()

    class Meta:
        model = School
        fields = [
            "id", "name", "address", "phone", "email", "logo",
            "school_type", "is_active", "years_count", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_years_count(self, obj):
        return obj.years.count()


class SchoolYearSerializer(serializers.ModelSerializer):
    school_name = serializers.CharField(source="school.name", read_only=True)
    classes_count = serializers.SerializerMethodField()

    class Meta:
        model = SchoolYear
        fields = [
            "id", "school", "school_name", "name", "start_date",
            "end_date", "is_active", "classes_count", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_classes_count(self, obj):
        return obj.classes.count()


class SchoolClassSerializer(serializers.ModelSerializer):
    school_year_name = serializers.CharField(source="school_year.name", read_only=True)
    students_count = serializers.SerializerMethodField()

    class Meta:
        model = SchoolClass
        fields = [
            "id", "school_year", "school_year_name", "name", "level",
            "section", "school_type", "students_count", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_students_count(self, obj):
        return obj.students.count() if hasattr(obj, "students") else 0
