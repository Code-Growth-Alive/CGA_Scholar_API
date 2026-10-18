from django.contrib.auth import get_user_model
from rest_framework import serializers

from .models import (
    Feature,
    Plan,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name", "role",
            "phone", "sexe", "address", "is_active", "failed_attempts",
            "locked_until", "password",
        ]
        read_only_fields = ["failed_attempts", "locked_until"]

    def create(self, validated_data):
        validated_data.pop("created_by", None)  # L'utilisateur n'a pas de champ created_by
        password = validated_data.pop("password", None)
        user = User(**validated_data)
        if password:
            user.set_password(password)
        else:
            user.set_unusable_password()
        user.save()
        return user

    def update(self, instance, validated_data):
        validated_data.pop("created_by", None)
        password = validated_data.pop("password", None)
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        if password:
            instance.set_password(password)
        instance.save()
        return instance


class LogoutSerializer(serializers.Serializer):
    refresh = serializers.CharField(required=False)


class MeSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name", "role",
            "phone", "sexe", "address", "is_active",
        ]


class PlanSerializer(serializers.ModelSerializer):
    features = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Plan
        fields = ["id", "code", "name", "description", "features"]


class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = ["id", "code", "name", "description", "plans"]


class SchoolSerializer(serializers.ModelSerializer):
    owner_name = serializers.CharField(source="get_owner_name", read_only=True)

    class Meta:
        model = School
        fields = [
            "id", "name", "legal_name", "logo", "address", "phone", "website",
            "approval_number", "active_currencies", "owner", "owner_name",
            "is_active", "created_at", "updated_at",
        ]


class SchoolYearSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolYear
        fields = [
            "id", "school", "name", "start_date", "end_date", "is_active",
            "created_at", "updated_at",
        ]


class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = [
            "id", "school", "plan", "start_date", "end_date",
            "extra_features", "created_at", "updated_at",
        ]


class SchoolSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = SchoolSettings
        fields = [
            "id", "school", "outflow_approval_threshold_usd",
            "outflow_approval_threshold_cdf", "overpayment_policy",
        ]
