from __future__ import annotations

import uuid

from django.db import models


class ModelVersion(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    version = models.CharField(max_length=128, unique=True, db_index=True)
    feature_set_version = models.CharField(max_length=128)
    data_version = models.CharField(max_length=128, default="data_nckh_ver2")
    artifact_uri = models.TextField()
    label_mapping = models.JSONField(default=dict)
    metrics = models.JSONField(default=dict)
    config = models.JSONField(default=dict)
    global_explanation = models.JSONField(default=dict)
    is_active = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "model_versions"

    def __str__(self) -> str:
        return f"{self.version} (active={self.is_active})"


class PredictionResult(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        "students.Student",
        on_delete=models.CASCADE,
        related_name="prediction_results",
    )
    survey_response = models.ForeignKey(
        "surveys.SurveyResponse",
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="predictions",
    )
    model_version = models.ForeignKey(
        ModelVersion,
        on_delete=models.PROTECT,
        related_name="predictions",
    )
    predicted_label = models.CharField(max_length=128)
    predicted_label_vi = models.CharField(max_length=255)
    confidence = models.FloatField()
    probabilities = models.JSONField()
    warning_flags = models.JSONField(default=list)
    input_snapshot = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "prediction_results"

    def __str__(self) -> str:
        return f"Prediction {self.id} → {self.predicted_label_vi} ({self.confidence:.0%})"


class XAIExplanation(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    prediction_result = models.OneToOneField(
        PredictionResult,
        on_delete=models.CASCADE,
        related_name="explanation",
    )
    method = models.CharField(max_length=64, default="feature_importance_proxy")
    local_explanation = models.JSONField()
    raw_values = models.JSONField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "xai_explanations"
