from __future__ import annotations

from rest_framework import serializers

from .models import PredictionResult, XAIExplanation


class PredictionReadSerializer(serializers.ModelSerializer):
    prediction_id = serializers.UUIDField(source="id", read_only=True)
    student_id = serializers.UUIDField(read_only=True)
    survey_response_id = serializers.UUIDField(allow_null=True, read_only=True)
    model_version = serializers.CharField(source="model_version.version", read_only=True)
    feature_set_version = serializers.CharField(source="model_version.feature_set_version", read_only=True)
    explanation = serializers.SerializerMethodField()
    created_at = serializers.DateTimeField(format="iso-8601", read_only=True)

    class Meta:
        model = PredictionResult
        fields = [
            "prediction_id",
            "student_id",
            "survey_response_id",
            "model_version",
            "feature_set_version",
            "predicted_label",
            "predicted_label_vi",
            "confidence",
            "probabilities",
            "warning_flags",
            "explanation",
            "created_at",
        ]

    def get_explanation(self, obj: PredictionResult) -> dict:
        try:
            return obj.explanation.local_explanation
        except XAIExplanation.DoesNotExist:
            return {"positive": [], "negative": []}
