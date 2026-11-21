from django.contrib import admin

from .models import (
    Allocation,
    AllocationRule,
    Attachment,
    CashBox,
    CashClosure,
    ExpenseCategory,
    ExchangeRate,
    Transaction,
)


@admin.register(CashBox)
class CashBoxAdmin(admin.ModelAdmin):
    list_display = ["code", "label", "direction", "cashier", "school", "is_active"]
    list_filter = ["is_active", "school"]


@admin.register(ExpenseCategory)
class ExpenseCategoryAdmin(admin.ModelAdmin):
    list_display = ["label", "direction", "school"]


@admin.register(ExchangeRate)
class ExchangeRateAdmin(admin.ModelAdmin):
    list_display = ["date", "source_currency", "target_currency", "rate", "school"]


@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = [
        "number", "type", "amount", "currency", "status",
        "cash_box", "date", "student",
    ]
    list_filter = ["type", "status", "currency"]
    search_fields = ["number", "reference", "counterparty"]

    def has_change_permission(self, request, obj=None):
        # Les transactions comptabilisées sont immuables, y compris dans l'administration.
        if obj is not None and obj.status == Transaction.Status.POSTED:
            return False
        return super().has_change_permission(request, obj)

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(AllocationRule)
class AllocationRuleAdmin(admin.ModelAdmin):
    list_display = ["code", "label", "school", "source_type", "cash_box", "is_active"]
    list_filter = ["is_active", "code", "school"]


@admin.register(Allocation)
class AllocationAdmin(admin.ModelAdmin):
    list_display = ["source", "bucket", "amount", "currency", "status", "is_reversal", "school"]
    list_filter = ["bucket", "status", "is_reversal", "school"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Attachment)
class AttachmentAdmin(admin.ModelAdmin):
    list_display = ["transaction", "file"]


@admin.register(CashClosure)
class CashClosureAdmin(admin.ModelAdmin):
    list_display = ["cash_box", "date", "currency", "theoretical_balance", "counted_balance", "gap"]
