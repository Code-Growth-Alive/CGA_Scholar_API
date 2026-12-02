from decimal import Decimal

from rest_framework import serializers

from .models import FeeItem, FeeScale, Installment, StudentDebt
from core.validation import validate_school_year_open


class FeeItemSerializer(serializers.ModelSerializer):
    direction_name = serializers.CharField(source="direction.name", read_only=True, default=None)
    scope = serializers.SerializerMethodField()

    class Meta:
        model = FeeItem
        fields = [
            "id", "school", "label", "direction", "direction_name", "classes",
            "scope", "is_active", "created_at", "updated_at",
        ]
        extra_kwargs = {"classes": {"required": False}}

    def get_scope(self, obj) -> str:
        if obj.classes.exists():
            return "classes"
        return "direction" if obj.direction_id else "school"

    def validate(self, attrs):
        school = attrs.get("school") or getattr(self.instance, "school", None)
        direction = attrs.get("direction", getattr(self.instance, "direction", None))
        classes = attrs.get("classes")
        if direction is not None and school is not None and direction.school_id != school.pk:
            raise serializers.ValidationError(
                {"direction": "Cette direction appartient à un autre établissement."}
            )
        for school_class in classes or []:
            if school is not None and school_class.direction.school_id != school.pk:
                raise serializers.ValidationError(
                    {"classes": f"La classe « {school_class} » appartient à un autre établissement."}
                )
            if direction is not None and school_class.direction_id != direction.pk:
                raise serializers.ValidationError(
                    {"classes": f"La classe « {school_class} » n'appartient pas à la direction choisie."}
                )
        return attrs


class InstallmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Installment
        fields = ["id", "fee_scale", "rank", "due_date", "amount"]


class FeeScaleSerializer(serializers.ModelSerializer):
    installments = InstallmentSerializer(many=True, read_only=True)
    fee_item_label = serializers.CharField(source="fee_item.label", read_only=True)
    class_name = serializers.CharField(source="school_class.name", read_only=True)

    class Meta:
        model = FeeScale
        fields = [
            "id", "fee_item", "fee_item_label", "school_class", "class_name",
            "school_year", "amount", "currency", "installments",
        ]

    def validate(self, attrs):
        validate_school_year_open(
            attrs.get("school_year") or getattr(self.instance, "school_year", None)
        )
        amount = attrs.get("amount")
        if amount is not None and amount <= 0:
            raise serializers.ValidationError({"amount": "Le montant doit être positif."})
        fee_item = attrs.get("fee_item") or getattr(self.instance, "fee_item", None)
        school_class = attrs.get("school_class") or getattr(self.instance, "school_class", None)
        if fee_item is not None and school_class is not None and not fee_item.applies_to(school_class):
            raise serializers.ValidationError(
                {"school_class": "Cette rubrique de frais ne s'applique pas à cette classe."}
            )
        return attrs


class FeeConfigureSerializer(serializers.Serializer):
    """Barème identique pour toutes les classes visées d'une rubrique."""

    school_year = serializers.IntegerField()
    amount = serializers.DecimalField(
        max_digits=14, decimal_places=2, min_value=Decimal("0.01")
    )
    currency = serializers.ChoiceField(choices=["USD", "CDF"])
    classes = serializers.ListField(
        child=serializers.IntegerField(), required=False,
        help_text="Vide = toutes les classes couvertes par la rubrique.",
    )


class StudentDebtSerializer(serializers.ModelSerializer):
    solvency_status = serializers.CharField(read_only=True)
    remaining = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    net_due = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    amount_paid = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    fee_item_label = serializers.CharField(source="fee_item.label", read_only=True)

    class Meta:
        model = StudentDebt
        fields = [
            "id", "student", "fee_item", "fee_item_label", "school_year", "amount_due",
            "currency", "discount_amount", "discount_reason",
            "discount_approved_by", "net_due", "amount_paid", "remaining",
            "solvency_status", "created_at", "updated_at",
        ]
        read_only_fields = ["discount_approved_by"]

    def validate(self, attrs):
        validate_school_year_open(
            attrs.get("school_year") or getattr(self.instance, "school_year", None)
        )
        return attrs
