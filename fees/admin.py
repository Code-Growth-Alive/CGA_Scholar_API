from django.contrib import admin

from .models import FeeItem, FeeScale, Installment, StudentDebt


class InstallmentInline(admin.TabularInline):
    model = Installment
    extra = 0


@admin.register(FeeItem)
class FeeItemAdmin(admin.ModelAdmin):
    list_display = ["label", "direction", "school", "is_active"]
    list_filter = ["is_active", "school"]


@admin.register(FeeScale)
class FeeScaleAdmin(admin.ModelAdmin):
    list_display = ["fee_item", "school_class", "school_year", "amount", "currency"]
    inlines = [InstallmentInline]


@admin.register(StudentDebt)
class StudentDebtAdmin(admin.ModelAdmin):
    list_display = [
        "student", "fee_item", "school_year", "amount_due",
        "currency", "discount_amount",
    ]
    list_filter = ["school_year", "currency"]
