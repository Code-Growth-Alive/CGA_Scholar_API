from decimal import Decimal

from django.db import transaction as db_transaction
from rest_framework import serializers

from .models import (
    Allocation,
    AllocationRule,
    AllocationRuleLine,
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
        read_only_fields = ["set_by"]

    def validate(self, attrs):
        source = attrs.get("source_currency", getattr(self.instance, "source_currency", None))
        target = attrs.get("target_currency", getattr(self.instance, "target_currency", None))
        rate = attrs.get("rate", getattr(self.instance, "rate", None))
        if source and source == target:
            raise serializers.ValidationError(
                {"target_currency": "Les devises source et cible doivent être différentes."}
            )
        if rate is not None and rate <= 0:
            raise serializers.ValidationError({"rate": "Le taux doit être positif."})
        return attrs


class TransactionSerializer(serializers.ModelSerializer):
    signed_amount = serializers.DecimalField(
        max_digits=14, decimal_places=2, read_only=True
    )
    flow = serializers.SerializerMethodField()
    type_display = serializers.CharField(source="get_type_display", read_only=True)
    status_display = serializers.CharField(source="get_status_display", read_only=True)

    def get_flow(self, obj) -> str:
        return "out" if obj.is_outflow else "in"

    pending_reversal = serializers.SerializerMethodField(
        help_text="Identifiant de la demande d'extourne en attente (null si aucune)."
    )

    def get_pending_reversal(self, obj) -> int | None:
        if hasattr(obj, "pending_reversal_id"):  # annoté par TransactionViewSet
            return obj.pending_reversal_id
        from core.models import ApprovalRequest

        return (
            ApprovalRequest.objects.filter(
                entity="treasury.Transaction",
                entity_id=str(obj.pk),
                action=ApprovalRequest.Action.REVERSE,
                status=ApprovalRequest.Status.PENDING,
            )
            .values_list("pk", flat=True)
            .first()
        )

    class Meta:
        model = Transaction
        fields = [
            "id", "school", "cash_box", "type", "type_display", "flow", "number",
            "date", "amount", "signed_amount", "currency", "exchange_rate",
            "applied_amount", "applied_currency", "applied_rate", "method", "reference",
            "reason", "counterparty", "student", "fee_item", "category",
            "payroll_ref", "allocation_bucket", "status", "status_display",
            "reversal_of", "pending_reversal", "idempotency_key",
            "approved_by", "disbursed_by", "disbursed_at", "posted_at",
            "created_at", "updated_at",
        ]
        read_only_fields = [
            "number", "status", "approved_by", "disbursed_by", "disbursed_at",
            "reversal_of", "posted_at", "applied_amount", "applied_currency", "applied_rate",
        ]


class AttachmentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Attachment
        fields = ["id", "transaction", "file", "created_at", "updated_at"]


class AllocationRuleLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = AllocationRuleLine
        fields = ["id", "bucket", "percent"]

    def validate_percent(self, value):
        if value < 0 or value > 100:
            raise serializers.ValidationError("Le pourcentage doit être compris entre 0 et 100.")
        return value


class AllocationRuleSerializer(serializers.ModelSerializer):
    lines = AllocationRuleLineSerializer(many=True)

    class Meta:
        model = AllocationRule
        fields = [
            "id", "school", "code", "label", "source_type", "cash_box",
            "is_active", "lines", "created_at", "updated_at",
        ]

    def validate(self, attrs):
        lines = attrs.get("lines", [])
        total = sum((line.get("percent") or Decimal("0.00") for line in lines), Decimal("0.00"))
        if total > 100:
            raise serializers.ValidationError({"lines": "La somme des pourcentages dépasse 100."})
        school = attrs.get("school") or getattr(self.instance, "school", None)
        cash_box = attrs.get("cash_box")
        if cash_box and school and cash_box.school_id != school.pk:
            raise serializers.ValidationError({"cash_box": "Ce compte appartient à un autre établissement."})
        return attrs

    @db_transaction.atomic
    def create(self, validated_data):
        lines = validated_data.pop("lines")
        rule = AllocationRule.objects.create(**validated_data)
        for line in lines:
            AllocationRuleLine.objects.create(rule=rule, **line)
        return rule

    @db_transaction.atomic
    def update(self, instance, validated_data):
        lines = validated_data.pop("lines", None)
        for field, value in validated_data.items():
            setattr(instance, field, value)
        instance.save()
        if lines is not None:
            incoming = {line["bucket"]: line["percent"] for line in lines}
            for line in instance.lines.all():
                if line.bucket in incoming:
                    line.percent = incoming.pop(line.bucket)
                    line.save()
                elif not line.allocations.exists():
                    line.delete()
            for bucket, percent in incoming.items():
                AllocationRuleLine.objects.create(
                    rule=instance, bucket=bucket, percent=percent
                )
        return instance


class AllocationSerializer(serializers.ModelSerializer):
    signed_amount = serializers.DecimalField(
        max_digits=14, decimal_places=2, read_only=True
    )

    class Meta:
        model = Allocation
        fields = [
            "id", "school", "source", "rule", "line", "bucket", "amount",
            "currency", "cash_box", "status", "is_reversal", "reversal_of",
            "reason", "signed_amount", "created_at", "updated_at",
        ]
        read_only_fields = fields


class CashClosureSerializer(serializers.ModelSerializer):
    class Meta:
        model = CashClosure
        fields = [
            "id", "school", "cash_box", "date", "currency",
            "theoretical_balance", "counted_balance", "gap",
            "created_at", "updated_at",
        ]
