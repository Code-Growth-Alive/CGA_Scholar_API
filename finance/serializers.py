from rest_framework import serializers

from .models import (
    CashRegister, CashRegisterBalance, FeeSchedule,
    Student, StudentClass,
    StudentPayment, OtherEntry, Expense,
)


class CashRegisterSerializer(serializers.ModelSerializer):
    balance = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)
    cashier_name = serializers.CharField(source="cashier.get_full_name", read_only=True)

    class Meta:
        model = CashRegister
        fields = [
            "id", "name", "school", "cashier", "cashier_name",
            "school_type", "is_active", "balance", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class CashRegisterBalanceSerializer(serializers.ModelSerializer):
    computed_closing = serializers.DecimalField(max_digits=15, decimal_places=2, read_only=True)

    class Meta:
        model = CashRegisterBalance
        fields = [
            "id", "cash_register", "balance_date", "opening",
            "closing", "computed_closing", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class FeeScheduleSerializer(serializers.ModelSerializer):
    class_name = serializers.CharField(source="school_class.__str__", read_only=True)

    class Meta:
        model = FeeSchedule
        fields = [
            "id", "school_year", "school_class", "class_name",
            "term", "amount", "created_at",
        ]
        read_only_fields = ["id", "created_at"]


class StudentSerializer(serializers.ModelSerializer):
    full_name = serializers.SerializerMethodField()

    class Meta:
        model = Student
        fields = [
            "id", "matricule", "first_name", "last_name", "full_name",
            "date_of_birth", "gender", "parent_name", "parent_phone",
            "school", "photo", "is_active", "created_at",
        ]
        read_only_fields = ["id", "created_at"]

    def get_full_name(self, obj):
        return f"{obj.first_name} {obj.last_name}"


class StudentClassSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.__str__", read_only=True)
    class_name = serializers.CharField(source="school_class.__str__", read_only=True)

    class Meta:
        model = StudentClass
        fields = [
            "id", "student", "student_name", "school_class",
            "class_name", "school_year", "enrolled_at",
        ]
        read_only_fields = ["id", "enrolled_at"]


class StudentPaymentSerializer(serializers.ModelSerializer):
    student_name = serializers.CharField(source="student.__str__", read_only=True)
    recorded_by_name = serializers.CharField(source="recorded_by.get_full_name", read_only=True)

    class Meta:
        model = StudentPayment
        fields = [
            "id", "receipt_number", "student", "student_name",
            "school_class", "amount", "payment_date", "payment_method",
            "motif", "cash_register", "recorded_by", "recorded_by_name",
            "notes", "created_at",
        ]
        read_only_fields = ["id", "receipt_number", "recorded_by", "created_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être supérieur à zéro.")
        return value


class OtherEntrySerializer(serializers.ModelSerializer):
    recorded_by_name = serializers.CharField(source="recorded_by.get_full_name", read_only=True)

    class Meta:
        model = OtherEntry
        fields = [
            "id", "receipt_number", "amount", "entry_date", "source_name",
            "source_type", "motif", "cash_register", "recorded_by",
            "recorded_by_name", "notes", "created_at",
        ]
        read_only_fields = ["id", "receipt_number", "recorded_by", "created_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être supérieur à zéro.")
        return value


class ExpenseSerializer(serializers.ModelSerializer):
    recorded_by_name = serializers.CharField(source="recorded_by.get_full_name", read_only=True)

    class Meta:
        model = Expense
        fields = [
            "id", "receipt_number", "amount", "expense_date", "beneficiary",
            "category", "motif", "cash_register", "recorded_by",
            "recorded_by_name", "notes", "created_at",
        ]
        read_only_fields = ["id", "receipt_number", "recorded_by", "created_at"]

    def validate_amount(self, value):
        if value <= 0:
            raise serializers.ValidationError("Le montant doit être supérieur à zéro.")
        return value
