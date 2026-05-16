from django.contrib import admin

from .models import ModelVersion, PredictionResult, XAIExplanation


@admin.register(ModelVersion)
class ModelVersionAdmin(admin.ModelAdmin):
    list_display = ["version", "feature_set_version", "is_active", "created_at"]
    list_filter = ["is_active"]


@admin.register(PredictionResult)
class PredictionResultAdmin(admin.ModelAdmin):
    list_display = ["id", "student", "predicted_label_vi", "confidence", "created_at"]
    list_filter = ["predicted_label"]
    raw_id_fields = ["student", "model_version"]


@admin.register(XAIExplanation)
class XAIExplanationAdmin(admin.ModelAdmin):
    list_display = ["id", "prediction_result", "method", "created_at"]
