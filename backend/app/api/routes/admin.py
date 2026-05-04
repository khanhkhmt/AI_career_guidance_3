from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import func, select
from sqlalchemy.orm import Session

from backend.app.api.deps import require_roles
from backend.app.db.session import get_db
from backend.app.models import ModelVersion, PredictionResult, Student, User
from backend.app.schemas.model_version import ModelVersionRead

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/model-versions", response_model=list[ModelVersionRead])
def model_versions(
    _: User = Depends(require_roles("admin", "counselor")),
    db: Session = Depends(get_db),
) -> list[ModelVersionRead]:
    models = db.scalars(select(ModelVersion).order_by(ModelVersion.created_at.desc())).all()
    return [
        ModelVersionRead(
            id=model.id,
            version=model.version,
            feature_set_version=model.feature_set_version,
            artifact_uri=model.artifact_uri,
            metrics=model.metrics,
            config=model.config,
            is_active=model.is_active,
        )
        for model in models
    ]


@router.get("/statistics")
def statistics(
    _: User = Depends(require_roles("admin", "counselor")),
    db: Session = Depends(get_db),
) -> dict:
    total_students = int(db.scalar(select(func.count(Student.id))) or 0)
    total_predictions = int(db.scalar(select(func.count(PredictionResult.id))) or 0)
    average_confidence = float(db.scalar(select(func.avg(PredictionResult.confidence))) or 0)

    label_rows = db.execute(
        select(PredictionResult.predicted_label_vi, func.count(PredictionResult.id))
        .group_by(PredictionResult.predicted_label_vi)
        .order_by(func.count(PredictionResult.id).desc())
    ).all()
    confidence_rows = db.scalars(select(PredictionResult.confidence)).all()
    warning_rows = db.scalars(select(PredictionResult.warning_flags)).all()

    confidence_buckets = {
        "Cao": 0,
        "Trung binh": 0,
        "Thap": 0,
    }
    for confidence in confidence_rows:
        if confidence >= 0.75:
            confidence_buckets["Cao"] += 1
        elif confidence >= 0.55:
            confidence_buckets["Trung binh"] += 1
        else:
            confidence_buckets["Thap"] += 1

    warning_count = sum(1 for flags in warning_rows if flags)
    clear_count = max(total_predictions - warning_count, 0)

    return {
        "total_students": total_students,
        "total_predictions": total_predictions,
        "average_confidence": average_confidence,
        "low_confidence_count": confidence_buckets["Thap"],
        "warning_count": warning_count,
        "label_distribution": [
            {"label": label or "Chua co nhan", "count": int(count)}
            for label, count in label_rows
        ],
        "confidence_buckets": [
            {"label": label, "count": count}
            for label, count in confidence_buckets.items()
        ],
        "warning_distribution": [
            {"label": "Can xem lai", "count": warning_count},
            {"label": "On dinh", "count": clear_count},
        ],
    }
