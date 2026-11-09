from rest_framework import serializers

from .models import (
    Attachment,
    CashBox,
    CashClosure,
    ExpenseCategory,
    ExchangeRate,
    Transaction,
)


class CashBoxSerializer(serializers.ModelSerializer):
    balance_usd = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)
    balance_cdf = serializers.DecimalField(max_digits=14, decimal_places=2, read_only=True)

    class Meta:
        model = CashBox
        fields = [
            "id", "school", "code", "label", "direction", "cashier",
            "is_active", "balance_usd", "balance_cdf",
            "created_at", "updated_at",
        ]


class ExpenseCategorySerializer(serializers.ModelSerializer):
    class Meta:
        model = ExpenseCategory
        fields = [
            "id", "school", "label", "direction", "is_active",
            "created_at", "updated_at",
        ]


class ExchangeRateSerializer(serializers.ModelSerializer):
    class Meta:
        model = ExchangeRate
        fields = [
            "id", "school", "date", "source_currency", "target_currency",
            "rate", "set_by",
        ]


class TransactionSerializer(serializers.ModelSerializer):
    signed_amount = serializers.DecimalField(
        max_digits=14, decimal_places=2, read_only=True
    )

    class Meta:
        model = Transaction
        fields = [
            "id", "school", "cash_box", "type", "number", "date", "amount",
            "signed_amount", "currency", "exchange_rate", "method", "reference",
            "reason", "counterparty", "student", "fee_item", "category",
            "payroll_ref", "status", "reversal_of", "idempotency_key",
            "approved_by", "posted_at", "created_at", "updated_at",
        ]
        read_only_fields = [
            "number", "status", "approved_by", "reversal_of", "posted_at",
        ]


class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = ["id", "transaction", "file", "created_at", "updated_at"]


class CashClosureSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashClosure
        fields = [
            "id", "school", "cash_box", "date", "currency",
            "theoretical_balance", "counted_balance", "gap",
            "created_at", "updated_at",
        ]
