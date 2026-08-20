from django.contrib import admin

from .models import (
    CashRegister, Student, StudentClass,
    StudentPayment, OtherEntry, Expense,
)


@admin.register(CashRegister)
class CashRegisterAdmin(admin.ModelAdmin):
    list_display = ("name", "school", "school_type", "cashier", "is_active")
    list_filter = ("school_type", "is_active")
    search_fields = ("name",)


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ("matricule", "first_name", "last_name", "school", "gender", "is_active")
    list_filter = ("school", "gender", "is_active")
    search_fields = ("matricule", "first_name", "last_name")


@admin.register(StudentClass)
class StudentClassAdmin(admin.ModelAdmin):
    list_display = ("student", "school_class", "school_year", "enrolled_at")
    list_filter = ("school_year",)


@admin.register(StudentPayment)
class StudentPaymentAdmin(admin.ModelAdmin):
    list_display = ("receipt_number", "student", "amount", "payment_date", "cash_register")
    list_filter = ("payment_method", "cash_register")
    search_fields = ("receipt_number", "student__first_name", "student__last_name")


@admin.register(OtherEntry)
class OtherEntryAdmin(admin.ModelAdmin):
    list_display = ("receipt_number", "source_name", "amount", "entry_date", "cash_register")
    list_filter = ("source_type", "cash_register")
    search_fields = ("receipt_number", "source_name")


@admin.register(Expense)
class ExpenseAdmin(admin.ModelAdmin):
    list_display = ("receipt_number", "beneficiary", "amount", "expense_date", "category")
    list_filter = ("category", "cash_register")
    search_fields = ("receipt_number", "beneficiary")
