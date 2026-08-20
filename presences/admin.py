from django.contrib import admin

from .models import Teacher, TeacherAssignment, AttendanceSession, TeacherAttendance


class TeacherAssignmentInline(admin.TabularInline):
    model = TeacherAssignment
    extra = 0


@admin.register(Teacher)
class TeacherAdmin(admin.ModelAdmin):
    list_display = ("matricule", "user", "school", "hire_date", "is_active")
    list_filter = ("school", "is_active")
    search_fields = ("matricule", "user__first_name", "user__last_name")
    inlines = [TeacherAssignmentInline]


@admin.register(TeacherAssignment)
class TeacherAssignmentAdmin(admin.ModelAdmin):
    list_display = ("teacher", "school_class", "subject", "school_year")
    list_filter = ("school_year",)


class TeacherAttendanceInline(admin.TabularInline):
    model = TeacherAttendance
    extra = 0


@admin.register(AttendanceSession)
class AttendanceSessionAdmin(admin.ModelAdmin):
    list_display = ("date", "school", "school_year", "is_closed", "created_by")
    list_filter = ("is_closed", "school")
    inlines = [TeacherAttendanceInline]


@admin.register(TeacherAttendance)
class TeacherAttendanceAdmin(admin.ModelAdmin):
    list_display = ("teacher", "session", "status", "arrival_time")
    list_filter = ("status",)
