from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import (
    Assignment,
    Class,
    Direction,
    Staff,
    Student,
    StudentClassHistory,
)
from core.validation import validate_school_year_open

User = get_user_model()


class DirectionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Direction
        fields = [
            "id", "school", "code", "name", "description",
            "created_at", "updated_at",
        ]


class ClassSerializer(serializers.ModelSerializer):
    class Meta:
        model = Class
        fields = [
            "id", "direction", "name", "level", "option",
            "created_at", "updated_at",
        ]


class StaffSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = Staff
        fields = [
            "id", "username", "email", "first_name", "last_name", "role",
            "phone", "sexe", "address", "is_active",
            "employee_number", "staff_type", "school", "direction",
            "hire_date", "photo", "password",
        ]

    def create(self, validated_data):
        validated_data.pop("created_by", None)  # Le MTI de User n'a pas de champ created_by
        password = validated_data.pop("password", None)
        staff = Staff(**validated_data)
        if password:
            staff.set_password(password)
        else:
            staff.set_unusable_password()
        staff.save()
        return staff

    def update(self, instance, validated_data):
        validated_data.pop("created_by", None)
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class StudentSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = Student
        fields = [
            "id", "username", "email", "first_name", "last_name", "role",
            "phone", "sexe", "address", "is_active",
            "matricule", "school", "birth_date", "photo",
            "guardian_name", "guardian_phone", "password",
        ]
        read_only_fields = ["matricule"]

    def create(self, validated_data):
        validated_data.pop("created_by", None)  # Le MTI de User n'a pas de champ created_by
        password = validated_data.pop("password", None)
        student = Student(**validated_data)
        if password:
            student.set_password(password)
        else:
            student.set_unusable_password()
        student.save()
        return student

    def update(self, instance, validated_data):
        validated_data.pop("created_by", None)
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class StudentClassHistorySerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentClassHistory
        fields = [
            "id", "student", "school_class", "school_year",
            "start_date", "end_date",
        ]

    def validate(self, attrs):
        validate_school_year_open(
            attrs.get("school_year") or getattr(self.instance, "school_year", None)
        )
        return attrs


class AssignmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Assignment
        fields = [
            "id", "staff", "school_class", "subject", "school_year",
            "created_at", "updated_at",
        ]
