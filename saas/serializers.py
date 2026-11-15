from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken

from .models import (
    Feature,
    Plan,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
)

User = get_user_model()

MAX_FAILED_ATTEMPTS = getattr(settings, "AUTH_MAX_FAILED_ATTEMPTS", 5)
LOCKOUT_MINUTES = getattr(settings, "AUTH_LOCKOUT_MINUTES", 15)
PASSWORD_RESET_TIMEOUT = getattr(settings, "PASSWORD_RESET_TIMEOUT", 3600)


def _validate_password(password, user=None):
    try:
        validate_password(password, user=user)
    except Exception as exc:
        raise serializers.ValidationError({"password": list(exc.messages)})


class LoginSerializer(serializers.Serializer):
    """Authentification par nom d'utilisateur ou e-mail, avec verrouillage."""

    username = serializers.CharField(required=False, allow_blank=True)
    email = serializers.CharField(required=False, allow_blank=True)
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        identifier = (attrs.get("username") or attrs.get("email") or "").strip()
        password = attrs.get("password") or ""
        if not identifier or not password:
            raise serializers.ValidationError(
                {"detail": "Nom d'utilisateur (ou e-mail) et mot de passe requis."}
            )

        user = (
            User.objects.filter(username__iexact=identifier).first()
            or User.objects.filter(email__iexact=identifier).first()
        )
        if user is None:
            raise AuthenticationFailed("Identifiants invalides.")

        if user.locked_until and not user.is_locked:
            user.locked_until = None
            user.failed_attempts = 0
            user.save(update_fields=["locked_until", "failed_attempts"])

        if user.is_locked:
            raise AuthenticationFailed(
                "Compte verrouillé suite à trop de tentatives. Réessayez plus tard."
            )
        if not user.is_active:
            raise AuthenticationFailed("Compte désactivé. Contactez un administrateur.")

        if not user.check_password(password):
            user.failed_attempts += 1
            if user.failed_attempts >= MAX_FAILED_ATTEMPTS:
                user.locked_until = timezone.now() + timedelta(minutes=LOCKOUT_MINUTES)
                user.failed_attempts = 0
            user.save(update_fields=["failed_attempts", "locked_until"])
            raise AuthenticationFailed("Identifiants invalides.")

        user.failed_attempts = 0
        user.locked_until = None
        user.last_login = timezone.now()
        user.save(update_fields=["failed_attempts", "locked_until", "last_login"])

        refresh = RefreshToken.for_user(user)
        refresh["role"] = user.role
        refresh["email"] = user.email
        refresh["name"] = user.get_full_name()
        if user.role != User.Role.CGA_ADMIN and not user.is_superuser:
            from core.models import AuditLog
            AuditLog.objects.create(
                user=user,
                school=None,
                action="login",
                entity="User",
                entity_id=str(user.pk),
                after={"role": user.role},
            )
        return {
            "refresh": str(refresh),
            "access": str(refresh.access_token),
            "user": MeSerializer(user).data,
        }


class RegisterSerializer(serializers.ModelSerializer):
    """Inscription libre. Le compte est inactif jusqu'à validation d'un admin."""

    password = serializers.CharField(write_only=True, min_length=8, trim_whitespace=False)
    password_confirm = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name",
            "phone", "sexe", "password", "password_confirm",
        ]

    def validate_username(self, value):
        if User.objects.filter(username__iexact=value).exists():
            raise serializers.ValidationError("Ce nom d'utilisateur est déjà pris.")
        return value

    def validate_email(self, value):
        if value and User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Cet e-mail est déjà utilisé.")
        return value

    def validate(self, attrs):
        if attrs.get("password") != attrs.get("password_confirm"):
            raise serializers.ValidationError(
                {"password_confirm": "Les mots de passe ne correspondent pas."}
            )
        _validate_password(attrs.get("password"))
        return attrs

    def create(self, validated_data):
        validated_data.pop("password_confirm", None)
        password = validated_data.pop("password")
        auto_activate = getattr(settings, "REGISTRATION_AUTO_ACTIVATE", False)
        user = User(**validated_data, is_active=auto_activate)
        user.set_password(password)
        user.save()
        return user


class ChangePasswordSerializer(serializers.Serializer):
    old_password = serializers.CharField(write_only=True, trim_whitespace=False)
    new_password = serializers.CharField(write_only=True, min_length=8, trim_whitespace=False)
    new_password_confirm = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_old_password(self, value):
        if not self.context["request"].user.check_password(value):
            raise serializers.ValidationError("Ancien mot de passe incorrect.")
        return value

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError(
                {"new_password_confirm": "Les mots de passe ne correspondent pas."}
            )
        _validate_password(attrs["new_password"], self.context["request"].user)
        return attrs

    def save(self, **kwargs):
        user = self.context["request"].user
        user.set_password(self.validated_data["new_password"])
        user.failed_attempts = 0
        user.locked_until = None
        user.save(update_fields=["password", "failed_attempts", "locked_until"])
        return user


class ForgotPasswordSerializer(serializers.Serializer):
    email = serializers.CharField(required=False, allow_blank=True)
    username = serializers.CharField(required=False, allow_blank=True)

    def validate(self, attrs):
        identifier = (attrs.get("email") or attrs.get("username") or "").strip()
        self.user = None
        if identifier:
            self.user = (
                User.objects.filter(email__iexact=identifier).first()
                or User.objects.filter(username__iexact=identifier).first()
            )
        return attrs

    def get_reset_payload(self):
        if not self.user:
            return None
        uid = urlsafe_base64_encode(force_bytes(self.user.pk))
        token = default_token_generator.make_token(self.user)
        return {"uid": uid, "token": token}


class ResetPasswordSerializer(serializers.Serializer):
    uid = serializers.CharField()
    token = serializers.CharField()
    new_password = serializers.CharField(write_only=True, min_length=8, trim_whitespace=False)
    new_password_confirm = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate(self, attrs):
        if attrs["new_password"] != attrs["new_password_confirm"]:
            raise serializers.ValidationError(
                {"new_password_confirm": "Les mots de passe ne correspondent pas."}
            )
        try:
            user_id = force_str(urlsafe_base64_decode(attrs["uid"]))
            user = User.objects.get(pk=user_id)
        except Exception:
            raise serializers.ValidationError({"uid": "Lien de réinitialisation invalide."})

        if not default_token_generator.check_token(user, attrs["token"]):
            raise serializers.ValidationError(
                {"token": "Lien de réinitialisation invalide ou expiré."}
            )
        _validate_password(attrs["new_password"], user)
        self.user = user
        return attrs

    def save(self, **kwargs):
        user = self.user
        user.set_password(self.validated_data["new_password"])
        user.failed_attempts = 0
        user.locked_until = None
        user.save(update_fields=["password", "failed_attempts", "locked_until"])
        return user


class AdminResetPasswordSerializer(serializers.Serializer):
    new_password = serializers.CharField(
        write_only=True, required=False, allow_blank=True, trim_whitespace=False
    )


class UserSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, required=False, min_length=8)

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name", "role",
            "phone", "sexe", "address", "is_active", "password",
        ]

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
    schools = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name", "role",
            "phone", "sexe", "address", "is_active",
            "schools",
        ]
        read_only_fields = ["id", "username", "role", "is_active"]

    def get_schools(self, obj):
        memberships = obj.school_memberships.select_related(
            "school", "direction", "cash_box"
        )
        return [
            {
                "school": membership.school_id,
                "school_name": membership.school.name,
                "direction": membership.direction_id,
                "cash_box": membership.cash_box_id,
                "is_primary": membership.is_primary,
            }
            for membership in memberships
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
    owner_name = serializers.SerializerMethodField()

    def get_owner_name(self, obj):
        return obj.owner.get_full_name() if obj.owner else None

    class Meta:
        model = School
        fields = [
            "id", "name", "legal_name", "logo", "address", "phone", "email", "website",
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
            "paper_size", "paper_width_mm", "paper_height_mm",
            "show_logo_on_documents", "document_header", "document_footer",
        ]
