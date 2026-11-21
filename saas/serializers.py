from datetime import timedelta

from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.contrib.auth.tokens import default_token_generator
from django.utils import timezone
from django.utils.encoding import force_bytes, force_str
from django.utils.http import urlsafe_base64_decode, urlsafe_base64_encode
from drf_spectacular.utils import extend_schema_field
from rest_framework import serializers
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.tokens import RefreshToken

from core.notifications import send_notification
from core.tenancy import effective_role, is_platform_admin, resolve_active_school_id

from .models import (
    Feature,
    Plan,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
    UserSchoolMembership,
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
        identifier = (attrs.get("email") or attrs.get("username") or "").strip()
        password = attrs.get("password") or ""
        if not identifier or not password:
            raise serializers.ValidationError(
                {"detail": "E-mail (ou nom d'utilisateur) et mot de passe requis."}
            )

        if "@" in identifier:
            user = User.objects.filter(email__iexact=identifier.lower()).first()
        else:
            user = (
                User.objects.filter(username__iexact=identifier).first()
                or User.objects.filter(email__iexact=identifier.lower()).first()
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
            locked_now = user.failed_attempts >= MAX_FAILED_ATTEMPTS
            if locked_now:
                user.locked_until = timezone.now() + timedelta(minutes=LOCKOUT_MINUTES)
                user.failed_attempts = 0
            user.save(update_fields=["failed_attempts", "locked_until"])
            if locked_now:
                send_notification(
                    "account_locked",
                    user=user,
                    message=(
                        "Votre compte a été verrouillé après trop de tentatives "
                        "de connexion infructueuses. Il sera déverrouillé automatiquement."
                    ),
                    include_school=False,
                )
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

    email = serializers.EmailField(required=True, allow_blank=False)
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
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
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
                User.objects.filter(email__iexact=identifier.lower()).first()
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

    def validate_email(self, value):
        value = value.strip().lower()
        queryset = User.objects.filter(email__iexact=value)
        if self.instance is not None:
            queryset = queryset.exclude(pk=self.instance.pk)
        if queryset.exists():
            raise serializers.ValidationError("Cet e-mail est déjà utilisé.")
        return value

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


class ActiveSchoolSerializer(serializers.Serializer):
    school = serializers.IntegerField()


class EffectiveRoleMixin:
    def _effective_role(self, user, school_id=None):
        return effective_role(user, school_id)


class MeSerializer(EffectiveRoleMixin, serializers.ModelSerializer):
    schools = serializers.SerializerMethodField()
    effective_role = serializers.SerializerMethodField()
    active_school = serializers.SerializerMethodField()
    is_platform_admin = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = [
            "id", "username", "email", "first_name", "last_name", "role",
            "effective_role", "phone", "sexe", "address", "is_active",
            "is_platform_admin", "active_school", "schools",
        ]
        read_only_fields = ["id", "username", "role", "is_active"]

    def _primary_school_id(self, obj):
        primary = obj.school_memberships.filter(
            is_active=True, is_primary=True
        ).order_by("pk").first()
        return primary.school_id if primary else None

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_effective_role(self, obj):
        request = self.context.get("request")
        school_id = resolve_active_school_id(request) if request is not None else None
        if school_id is None:
            school_id = self._primary_school_id(obj)
        return self._effective_role(obj, school_id)

    @extend_schema_field(serializers.BooleanField())
    def get_is_platform_admin(self, obj):
        return is_platform_admin(obj)

    @extend_schema_field(serializers.DictField(allow_null=True))
    def get_active_school(self, obj):
        request = self.context.get("request")
        school_id = resolve_active_school_id(request) if request is not None else None
        if school_id is None:
            school_id = self._primary_school_id(obj)
        if school_id is None:
            return None
        school = School.objects.filter(pk=school_id).first()
        return {"id": school.id, "name": school.name} if school else None

    @extend_schema_field(serializers.ListField(child=serializers.DictField()))
    def get_schools(self, obj):
        memberships = obj.school_memberships.filter(
            is_active=True
        ).select_related("school", "direction", "cash_box")
        return [
            {
                "id": membership.id,
                "school": membership.school_id,
                "school_name": membership.school.name,
                "role": membership.role,
                "role_display": membership.get_role_display() if membership.role else None,
                "effective_role": self._effective_role(obj, membership.school_id),
                "is_owner": membership.school.owner_id == obj.pk,
                "direction": membership.direction_id,
                "cash_box": membership.cash_box_id,
                "is_primary": membership.is_primary,
            }
            for membership in memberships
        ]


class UserSchoolMembershipSerializer(serializers.ModelSerializer):
    user_name = serializers.SerializerMethodField()
    school_name = serializers.CharField(source="school.name", read_only=True)
    role_display = serializers.SerializerMethodField()

    class Meta:
        model = UserSchoolMembership
        fields = [
            "id", "user", "user_name", "school", "school_name", "role",
            "role_display", "direction", "cash_box", "is_primary", "is_active",
        ]
        read_only_fields = ["school"]

    @extend_schema_field(serializers.CharField())
    def get_user_name(self, obj):
        return obj.user.get_full_name() or obj.user.username

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_role_display(self, obj):
        return obj.get_role_display() if obj.role else None

    def _school(self):
        view = self.context.get("view")
        school_id = view.kwargs.get("school_pk") if view else None
        if school_id is None and self.instance is not None:
            return self.instance.school
        return School.objects.get(pk=school_id)

    def validate(self, attrs):
        school = self._school()
        request = self.context.get("request")
        caller_is_admin = is_platform_admin(request.user) if request else False
        user = attrs.get("user") or (self.instance.user if self.instance else None)
        role = attrs.get("role", getattr(self.instance, "role", None))
        direction = attrs.get("direction", getattr(self.instance, "direction", None))
        cash_box = attrs.get("cash_box", getattr(self.instance, "cash_box", None))

        if role == User.Role.CGA_ADMIN and not caller_is_admin:
            raise serializers.ValidationError(
                {"role": "Le rôle administrateur plateforme ne peut pas être attribué."}
            )
        if user is not None and is_platform_admin(user) and not caller_is_admin:
            raise serializers.ValidationError(
                {"user": "Ce compte est administrateur plateforme."}
            )
        if direction is not None and direction.school_id != school.id:
            raise serializers.ValidationError(
                {"direction": "Cette direction appartient à un autre établissement."}
            )
        if cash_box is not None and cash_box.school_id != school.id:
            raise serializers.ValidationError(
                {"cash_box": "Cette caisse appartient à un autre établissement."}
            )
        if role == User.Role.CASHIER and cash_box is None:
            raise serializers.ValidationError(
                {"cash_box": "Une caisse est obligatoire pour un caissier."}
            )
        return attrs

    def save(self, **kwargs):
        is_primary = self.validated_data.get(
            "is_primary", getattr(self.instance, "is_primary", False)
        )
        user = self.validated_data.get("user", getattr(self.instance, "user", None))
        if is_primary and user is not None:
            others = UserSchoolMembership.objects.filter(user=user, is_primary=True)
            if self.instance is not None:
                others = others.exclude(pk=self.instance.pk)
            others.update(is_primary=False)
        return super().save(**kwargs)


class SchoolOwnerSerializer(serializers.Serializer):
    school = serializers.IntegerField(source="id", read_only=True)
    school_name = serializers.CharField(source="name", read_only=True)
    school_is_active = serializers.BooleanField(source="is_active", read_only=True)
    owner = serializers.IntegerField(source="owner_id", read_only=True)
    owner_username = serializers.SerializerMethodField()
    owner_name = serializers.SerializerMethodField()
    owner_email = serializers.SerializerMethodField()
    owner_phone = serializers.SerializerMethodField()
    owner_is_active = serializers.SerializerMethodField()
    owner_role = serializers.SerializerMethodField()
    membership_is_primary = serializers.SerializerMethodField()
    owned_schools_count = serializers.SerializerMethodField()

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_owner_username(self, obj):
        return obj.owner.username if obj.owner else None

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_owner_name(self, obj):
        return obj.owner.get_full_name() if obj.owner else None

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_owner_email(self, obj):
        return obj.owner.email if obj.owner else None

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_owner_phone(self, obj):
        return obj.owner.phone if obj.owner else None

    @extend_schema_field(serializers.BooleanField(allow_null=True))
    def get_owner_is_active(self, obj):
        return obj.owner.is_active if obj.owner else None

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_owner_role(self, obj):
        return obj.owner.role if obj.owner else None

    @extend_schema_field(serializers.BooleanField(allow_null=True))
    def get_membership_is_primary(self, obj):
        if obj.owner is None:
            return None
        membership = obj.user_memberships.filter(user=obj.owner).first()
        return membership.is_primary if membership else None

    @extend_schema_field(serializers.IntegerField())
    def get_owned_schools_count(self, obj):
        return School.objects.filter(owner=obj.owner).count() if obj.owner else 0


class SchoolOwnerUpdateSerializer(serializers.Serializer):
    owner = serializers.IntegerField(allow_null=True)


class PlanSerializer(serializers.ModelSerializer):
    features = serializers.PrimaryKeyRelatedField(many=True, read_only=True)

    class Meta:
        model = Plan
        fields = ["id", "code", "name", "description", "features"]


class PublicPlanSerializer(serializers.ModelSerializer):
    class Meta:
        model = Plan
        fields = ["id", "code", "name", "description"]


class PublicSchoolSerializer(serializers.ModelSerializer):
    class Meta:
        model = School
        fields = ["id", "name", "legal_name", "address", "phone", "website", "email"]


class FeatureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Feature
        fields = ["id", "code", "name", "description", "plans"]


class SchoolSerializer(serializers.ModelSerializer):
    owner_name = serializers.SerializerMethodField()

    @extend_schema_field(serializers.CharField(allow_null=True))
    def get_owner_name(self, obj):
        return obj.owner.get_full_name() if obj.owner else None

    def validate_owner(self, value):
        if value is not None and value.role != User.Role.DIRECTOR:
            raise serializers.ValidationError("Le propriétaire doit être un proviseur.")
        return value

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
