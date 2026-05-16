from __future__ import annotations

from typing import Any

from apps.predictions import model_client
from apps.predictions.models import ModelVersion, PredictionResult, XAIExplanation
from apps.students.models import Student
from apps.surveys.models import SurveyResponse
from apps.surveys.services import SurveyCatalogService
from common.exceptions import AppError


class PredictionService:
    def __init__(self, user) -> None:
        self.user = user
        self.catalog = SurveyCatalogService()

    def create(self, features: dict[str, Any], feature_set_version: str) -> dict[str, Any]:
        normalized = self.catalog.normalize_answers(features)

        model_version = ModelVersion.objects.filter(is_active=True).first()
        if not model_version:
            raise AppError("MODEL_NOT_READY", "Chưa có model version nào được kích hoạt.", 503, {})

        student = self._get_or_create_student()

        survey_response = SurveyResponse.objects.create(
            student=student,
            template_id="career_survey_v1",
            answers=features,
            normalized_features=normalized,
            submitted_by=self.user,
        )

        ai_result = model_client.predict(normalized)

        prediction = PredictionResult.objects.create(
            student=student,
            survey_response=survey_response,
            model_version=model_version,
            predicted_label=ai_result["predicted_label"],
            predicted_label_vi=ai_result["predicted_label_vi"],
            confidence=ai_result["confidence"],
            probabilities=ai_result["probabilities"],
            warning_flags=ai_result.get("warning_flags", []),
            input_snapshot=normalized,
        )

        XAIExplanation.objects.create(
            prediction_result=prediction,
            method="feature_importance_proxy",
            local_explanation=ai_result.get("explanation", {}),
        )

        return self._to_read(prediction, ai_result.get("explanation", {}))

    def get(self, prediction_id: str) -> dict[str, Any]:
        try:
            pred = (
                PredictionResult.objects
                .select_related("model_version", "survey_response")
                .prefetch_related("explanation")
                .get(id=prediction_id)
            )
        except PredictionResult.DoesNotExist:
            raise AppError("NOT_FOUND", "Không tìm thấy kết quả dự đoán.", 404, {})

        if self.user.role == "student":
            student = self._get_or_create_student()
            if str(pred.student_id) != str(student.id):
                raise AppError("FORBIDDEN", "Không có quyền truy cập.", 403, {})

        explanation: dict[str, Any] = {}
        try:
            explanation = pred.explanation.local_explanation
        except XAIExplanation.DoesNotExist:
            pass

        return self._to_read(pred, explanation)

    def _get_or_create_student(self) -> Student:
        student = Student.objects.filter(user=self.user).first()
        if student is None:
            student = Student.objects.create(user=self.user, full_name=self.user.full_name)
        return student

    def _to_read(self, pred: PredictionResult, explanation: dict[str, Any]) -> dict[str, Any]:
        return {
            "prediction_id": str(pred.id),
            "student_id": str(pred.student_id),
            "survey_response_id": str(pred.survey_response_id) if pred.survey_response_id else None,
            "model_version": pred.model_version.version,
            "feature_set_version": pred.model_version.feature_set_version,
            "predicted_label": pred.predicted_label,
            "predicted_label_vi": pred.predicted_label_vi,
            "confidence": pred.confidence,
            "probabilities": pred.probabilities,
            "warning_flags": pred.warning_flags,
            "explanation": explanation,
            "created_at": pred.created_at.isoformat(),
        }
