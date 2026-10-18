from django.contrib import admin

from .models import AuditLog, SequenceCounter


@admin.register(AuditLog)
class AuditLogAdmin(admin.ModelAdmin):
    list_display = ["timestamp", "action", "entity", "entity_id", "user", "ip"]
    list_filter = ["action", "entity"]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(SequenceCounter)
class SequenceCounterAdmin(admin.ModelAdmin):
    list_display = ["scope", "year", "last_value"]

    def has_delete_permission(self, request, obj=None):
        return False
