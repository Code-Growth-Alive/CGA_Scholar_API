from django.contrib import admin

from .models import (
    Assignment,
    Class,
    Direction,
    Staff,
    Student,
    StudentClassHistory,
)


@admin.register(Direction)
class DirectionAdmin(admin.ModelAdmin):
    list_display = ["name", "code", "school"]
    list_filter = ["code", "school"]


@admin.register(Class)
class ClassAdmin(admin.ModelAdmin):
    list_display = ["name", "level", "option", "direction"]
    list_filter = ["direction"]


@admin.register(Staff)
class StaffAdmin(admin.ModelAdmin):
    list_display = ["employee_number", "username", "staff_type", "school", "is_active"]
    list_filter = ["staff_type", "school", "is_active"]


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ["matricule", "username", "school", "guardian_name", "is_active"]
    list_filter = ["school", "is_active"]
    search_fields = ["matricule", "username", "first_name", "last_name"]


@admin.register(StudentClassHistory)
class StudentClassHistoryAdmin(admin.ModelAdmin):
    list_display = ["student", "school_class", "school_year", "start_date", "end_date"]


@admin.register(Assignment)
class AssignmentAdmin(admin.ModelAdmin):
    list_display = ["staff", "school_class", "subject", "school_year"]
    list_filter = ["school_year", "school_class"]
