from __future__ import annotations

from pydantic import BaseModel, Field


class FeatureImpact(BaseModel):
    feature: str
    display_name: str
    value: object
    impact: float


class PredictionExplanation(BaseModel):
    positive: list[FeatureImpact] = Field(default_factory=list)
    negative: list[FeatureImpact] = Field(default_factory=list)


class PredictionProbability(BaseModel):
    label: str
    label_vi: str
    probability: float


class PredictionCreate(BaseModel):
    student_id: str | None = None
    survey_response_id: str | None = None
    feature_set_version: str | None = None
    features: dict[str, object] | None = None


class PredictionRead(BaseModel):
    prediction_id: str
    student_id: str
    survey_response_id: str | None = None
    model_version: str
    feature_set_version: str
    predicted_label: str
    predicted_label_vi: str
    confidence: float
    probabilities: list[PredictionProbability]
    warning_flags: list[str]
    explanation: PredictionExplanation
    created_at: str


class RecommendationRequest(BaseModel):
    prediction_id: str


class RecommendationRead(BaseModel):
    prediction_id: str
    recommendation: str
