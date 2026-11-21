from django.contrib import admin

from .models import SyncAppliedUuid, SyncBatch, SyncChange, SyncDevice, SyncInboundRecord


@admin.register(SyncChange)
class SyncChangeAdmin(admin.ModelAdmin):
    list_display = ["id", "school", "entity", "entity_id", "operation", "revision", "created_at"]
    list_filter = ["entity", "operation", "school"]
    search_fields = ["entity_id", "client_uuid"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(SyncBatch)
class SyncBatchAdmin(admin.ModelAdmin):
    list_display = ["id", "batch_id", "school", "status", "created_at"]
    list_filter = ["status", "school"]
    search_fields = ["batch_id"]
    readonly_fields = ["created_at", "updated_at"]


@admin.register(SyncInboundRecord)
class SyncInboundRecordAdmin(admin.ModelAdmin):
    list_display = ["id", "batch", "entity", "client_uuid", "status"]
    list_filter = ["status", "entity"]


admin.site.register(SyncDevice)
admin.site.register(SyncAppliedUuid)
