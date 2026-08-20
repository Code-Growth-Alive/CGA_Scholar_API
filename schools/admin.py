from django.contrib import admin

from .models import School, SchoolYear, SchoolClass


class SchoolYearInline(admin.TabularInline):
    model = SchoolYear
    extra = 0


@admin.register(School)
class SchoolAdmin(admin.ModelAdmin):
    list_display = ("name", "school_type", "phone", "is_active")
    list_filter = ("school_type", "is_active")
    search_fields = ("name",)
    inlines = [SchoolYearInline]


@admin.register(SchoolYear)
class SchoolYearAdmin(admin.ModelAdmin):
    list_display = ("name", "school", "start_date", "end_date", "is_active")
    list_filter = ("is_active", "school")
    search_fields = ("name",)


@admin.register(SchoolClass)
class SchoolClassAdmin(admin.ModelAdmin):
    list_display = ("name", "school_year", "school_type", "level", "section")
    list_filter = ("school_type", "school_year")
    search_fields = ("name",)
