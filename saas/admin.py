from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import (
    Feature,
    Plan,
    School,
    SchoolSettings,
    SchoolYear,
    Subscription,
    User,
)


@admin.register(User)
class CustomUserAdmin(UserAdmin):
    fieldsets = UserAdmin.fieldsets + (
        ("CGA", {"fields": ("role", "phone", "sexe", "address", "failed_attempts", "locked_until")}),
    )
    list_display = ["username", "email", "role", "is_active"]
    list_filter = ["role", "is_active"]


@admin.register(Plan)
class PlanAdmin(admin.ModelAdmin):
    list_display = ["code", "name"]
    prepopulated_fields = {"name": ("code",)}


@admin.register(Feature)
class FeatureAdmin(admin.ModelAdmin):
    list_display = ["code", "name"]


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ["name", "phone", "owner", "is_active"]
    list_filter = ["is_active"]


@admin.register(SchoolYear)
class SchoolYearAdmin(admin.ModelAdmin):
    list_display = ["name", "school", "start_date", "end_date", "is_active"]
    list_filter = ["is_active", "school"]


@admin.register(Subscription)
class SubscriptionAdmin(admin.ModelAdmin):
    list_display = ["school", "plan", "start_date", "end_date"]


@admin.register(SchoolSettings)
class SchoolSettingsAdmin(admin.ModelAdmin):
    list_display = ["school", "overpayment_policy"]
