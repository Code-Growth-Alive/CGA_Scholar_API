from django.contrib import admin

from .models import AttendanceCorrection, AttendanceLine, AttendanceSession


class AttendanceLineInline(admin.TabularInline):
    model = AttendanceLine
    extra = 0


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ["direction", "date", "status", "school"]
    list_filter = ["status", "direction", "school"]
    inlines = [AttendanceLineInline]


@admin.register(AttendanceLine)
class AttendanceLineAdmin(admin.ModelAdmin):
    list_display = ["staff", "session", "status", "arrival_time"]
    list_filter = ["status"]


@admin.register(AttendanceCorrection)
class AttendanceCorrectionAdmin(admin.ModelAdmin):
    list_display = ["line", "old_status", "new_status", "corrected_by", "corrected_at"]
