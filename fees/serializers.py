from rest_framework import serializers

from .models import FeeItem, FeeScale, Installment, StudentDebt
from core.validation import validate_school_year_open


class FeeItemSerializer(serializers.ModelSerializer):
    class Meta:
        model = FeeItem
        fields = [
            "id", "school", "label", "direction", "is_active",
            "created_at", "updated_at",
        ]


class InstallmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Installment
        fields = ["id", "fee_scale", "rank", "due_date", "amount"]


class FeeScaleSerializer(serializers.ModelSerializer):
    installments = InstallmentSerializer(many=True, read_only=True)

    class Meta:
        model = FeeScale
        fields = [
            "id", "fee_item", "school_class", "school_year",
            "amount", "currency", "installments",
        ]

    def validate(self, attrs):
        validate_school_year_open(
            attrs.get("school_year") or getattr(self.instance, "school_year", None)
        )
        return attrs


class StudentDebtSerializer(serializers.ModelSerializer):
    solvency_status = serializers.CharField(read_only=True)
    remaining = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    net_due = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = StudentDebt
        fields = [
            "id", "student", "fee_item", "school_year", "amount_due",
            "currency", "discount_amount", "discount_reason",
            "discount_approved_by", "net_due", "remaining", "solvency_status",
            "created_at", "updated_at",
        ]
        read_only_fields = ["discount_approved_by"]

    def validate(self, attrs):
        validate_school_year_open(
            attrs.get("school_year") or getattr(self.instance, "school_year", None)
        )
        return attrs
