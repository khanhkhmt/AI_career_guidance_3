from __future__ import annotations

from fastapi import APIRouter, HTTPException

import model_service.config as cfg
from model_service.schemas import ModelInfoResponse, PredictRequest, PredictResponse
from model_service.services.inference_service import InferenceService

router = APIRouter()

_svc: InferenceService | None = None


def _get_service() -> InferenceService:
    global _svc
    if _svc is None:
        _svc = InferenceService(cfg.ACTIVE_ARTIFACT_DIR)
    return _svc


@router.get("/internal/health")
def health() -> dict:
    return {"status": "ok"}


@router.get("/internal/model-info", response_model=ModelInfoResponse)
def model_info() -> ModelInfoResponse:
    try:
        svc = _get_service()
        schema = svc.feature_schema()
        manifest = svc.manifest()
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "MODEL_NOT_READY", "message": "Model artifact chưa sẵn sàng.", "details": {}},
        ) from exc
    return ModelInfoResponse(
        model_version=manifest["model_version"],
        feature_set_version=schema["feature_set_version"],
        feature_count=schema["feature_count"],
        label_policy=schema.get("label_policy", ""),
        labels=schema.get("labels", []),
        confidence_policy=manifest.get("confidence_policy", {}),
        artifact_dir=str(cfg.ACTIVE_ARTIFACT_DIR),
    )


@router.post("/internal/predict", response_model=PredictResponse)
def predict(request: PredictRequest) -> PredictResponse:
    try:
        svc = _get_service()
        result = svc.predict(request.features)
    except FileNotFoundError as exc:
        raise HTTPException(
            status_code=503,
            detail={"code": "MODEL_NOT_READY", "message": "Model artifact chưa sẵn sàng.", "details": {}},
        ) from exc
    except Exception as exc:
        raise HTTPException(
            status_code=500,
            detail={"code": "PREDICTION_FAILED", "message": "Không thể chạy dự đoán.", "details": {"reason": str(exc)}},
        ) from exc
    return result
