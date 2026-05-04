from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.db.session import get_db
from backend.app.models import User
from backend.app.schemas.prediction import PredictionCreate, PredictionRead, RecommendationRead, RecommendationRequest
from backend.app.services.prediction_service import PredictionService
from backend.app.services.recommendation_service import RecommendationService

router = APIRouter(tags=["predictions"])


@router.post("/predictions", response_model=PredictionRead)
def create_prediction(
    payload: PredictionCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PredictionRead:
    return PredictionService(db).create_prediction(payload, current_user)


@router.get("/predictions/{prediction_id}", response_model=PredictionRead)
def get_prediction(
    prediction_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> PredictionRead:
    return PredictionService(db).get_prediction(prediction_id, current_user)


@router.post("/recommendations", response_model=RecommendationRead)
def create_recommendation(
    payload: RecommendationRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> RecommendationRead:
    prediction = PredictionService(db).get_prediction(payload.prediction_id, current_user)
    return RecommendationRead(
        prediction_id=payload.prediction_id,
        recommendation=RecommendationService().build(prediction),
    )
