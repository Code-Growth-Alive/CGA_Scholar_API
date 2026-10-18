from django.contrib import admin

from .models import Payslip, PayslipLine, SalaryAdvance, SalaryContract


class PayslipLineInline(admin.TabularInline):
    model = PayslipLine
    extra = 0


@admin.register(SalaryContract)
class SalaryContractAdmin(admin.ModelAdmin):
    list_display = ["staff", "base_amount", "currency", "start_date", "is_active"]
    list_filter = ["is_active", "currency"]


@admin.register(SalaryAdvance)
class SalaryAdvanceAdmin(admin.ModelAdmin):
    list_display = ["staff", "amount", "currency", "date", "remaining", "recovery_plan"]


@admin.register(Payslip)
class PayslipAdmin(admin.ModelAdmin):
    list_display = ["staff", "period", "gross", "net", "currency", "status"]
    list_filter = ["status", "currency"]
    inlines = [PayslipLineInline]
