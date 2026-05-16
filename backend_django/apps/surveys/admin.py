from django.contrib import admin

from .models import SurveyResponse


@admin.register(SurveyResponse)
class SurveyResponseAdmin(admin.ModelAdmin):
    list_display = ["id", "student", "template_id", "submitted_at"]
    list_filter = ["template_id"]
    raw_id_fields = ["student"]
