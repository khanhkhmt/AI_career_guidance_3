from django.contrib import admin

from .models import Student


@admin.register(Student)
class StudentAdmin(admin.ModelAdmin):
    list_display = ["full_name", "student_code", "school_name", "class_name", "created_at"]
    search_fields = ["full_name", "student_code", "school_name"]
    list_filter = ["school_name"]
