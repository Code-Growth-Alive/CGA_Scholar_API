from rest_framework import serializers

from .models import Payslip, PayslipLine, SalaryAdvance, SalaryContract


class SalaryContractSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalaryContract
        fields = [
            "id", "school", "staff", "base_amount", "currency",
            "start_date", "end_date", "is_active",
            "created_at", "updated_at",
        ]


class SalaryAdvanceSerializer(serializers.ModelSerializer):
    class Meta:
        model = SalaryAdvance
        fields = [
            "id", "school", "staff", "amount", "currency", "date",
            "transaction", "recovery_plan", "remaining",
            "created_at", "updated_at",
        ]
        read_only_fields = ["remaining"]


class PayslipLineSerializer(serializers.ModelSerializer):
    class Meta:
        model = PayslipLine
        fields = ["id", "payslip", "label", "type", "amount"]


class PayslipSerializer(serializers.ModelSerializer):
    lines = PayslipLineSerializer(many=True, read_only=True)

    class Meta:
        model = Payslip
        fields = [
            "id", "school", "staff", "period", "gross", "deductions",
            "advance_recovered", "net", "currency", "status", "number",
            "transaction", "lines", "created_at", "updated_at",
        ]
        read_only_fields = ["net", "number", "transaction", "status"]
