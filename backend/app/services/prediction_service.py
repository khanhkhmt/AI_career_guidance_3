from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.errors import AppError
from backend.app.models import ModelVersion, PredictionResult, Student, SurveyResponse, User, XAIExplanation
from backend.app.schemas.prediction import PredictionCreate, PredictionRead
from backend.app.services.ai_runtime import AIRuntimeService
from backend.app.services.survey_catalog import SurveyCatalogService


class PredictionService:
    def __init__(self, db: Session):
        self.db = db
        self.catalog = SurveyCatalogService()
        self.ai_runtime = AIRuntimeService()

    def create_prediction(self, request: PredictionCreate, actor: User) -> PredictionRead:
        student_id, features, survey_response_id = self._resolve_input(request, actor)
        model_version = self._active_model()
        ai_result = self.ai_runtime.predict(features)

        prediction = PredictionResult(
            student_id=student_id,
            survey_response_id=survey_response_id,
            model_version_id=model_version.id,
            predicted_label=ai_result["predicted_label"],
            predicted_label_vi=ai_result["predicted_label_vi"],
            confidence=float(ai_result["confidence"]),
            probabilities=ai_result["probabilities"],
            warning_flags=ai_result["warning_flags"],
            input_snapshot=features,
        )
        self.db.add(prediction)
        self.db.flush()
        self.db.add(
            XAIExplanation(
                prediction_result_id=prediction.id,
                method="feature_importance_proxy",
                local_explanation=ai_result["explanation"],
                raw_values={"latency_ms": ai_result.get("latency_ms")},
            )
        )
        self.db.commit()
        self.db.refresh(prediction)
        return self._to_read(prediction)

    def get_prediction(self, prediction_id: str, actor: User) -> PredictionRead:
        prediction = self.db.get(PredictionResult, prediction_id)
        if prediction is None:
            raise AppError("NOT_FOUND", "Không tìm thấy kết quả dự đoán.", 404)
        self._ensure_can_access_student(actor, prediction.student_id)
        return self._to_read(prediction)

    def _resolve_input(self, request: PredictionCreate, actor: User) -> tuple[str, dict, str | None]:
        if request.survey_response_id:
            survey = self.db.get(SurveyResponse, request.survey_response_id)
            if survey is None:
                raise AppError("NOT_FOUND", "Không tìm thấy survey response.", 404)
            self._ensure_can_access_student(actor, survey.student_id)
            return survey.student_id, survey.normalized_features, survey.id

        if not request.features:
            raise AppError("VALIDATION_ERROR", "Cần truyền features hoặc survey_response_id.", 422)

        student_id = request.student_id or self._default_student_id(actor)
        self._ensure_can_access_student(actor, student_id)
        features = self.catalog.normalize_answers(request.features)
        survey = SurveyResponse(
            student_id=student_id,
            answers=request.features,
            normalized_features=features,
            submitted_by=actor.id,
        )
        self.db.add(survey)
        self.db.flush()
        return student_id, features, survey.id

    def _active_model(self) -> ModelVersion:
        model = self.db.scalar(select(ModelVersion).where(ModelVersion.is_active.is_(True)))
        if model is None:
            raise AppError("MODEL_NOT_READY", "Chưa có model active.", 503)
        return model

    def _default_student_id(self, actor: User) -> str:
        student = self.db.scalar(select(Student).where(Student.user_id == actor.id))
        if student is None:
            raise AppError("VALIDATION_ERROR", "Tài khoản chưa có hồ sơ học sinh.", 422)
        return student.id

    def _ensure_can_access_student(self, actor: User, student_id: str) -> None:
        if actor.role in {"admin", "counselor"}:
            return
        student = self.db.get(Student, student_id)
        if student is None:
            raise AppError("NOT_FOUND", "Không tìm thấy hồ sơ học sinh.", 404)
        if student.user_id != actor.id:
            raise AppError("FORBIDDEN", "Bạn chỉ được xem dữ liệu của mình.", 403)

    def _to_read(self, prediction: PredictionResult) -> PredictionRead:
        explanation = prediction.explanation.local_explanation if prediction.explanation else {"positive": [], "negative": []}
        return PredictionRead(
            prediction_id=prediction.id,
            student_id=prediction.student_id,
            survey_response_id=prediction.survey_response_id,
            model_version=prediction.model_version.version,
            feature_set_version=prediction.model_version.feature_set_version,
            predicted_label=prediction.predicted_label,
            predicted_label_vi=prediction.predicted_label_vi,
            confidence=prediction.confidence,
            probabilities=prediction.probabilities,
            warning_flags=prediction.warning_flags,
            explanation=explanation,
            created_at=(prediction.created_at or datetime.now(timezone.utc)).isoformat(),
        )
