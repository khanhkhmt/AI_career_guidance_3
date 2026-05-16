from __future__ import annotations

from typing import Any

from pydantic import BaseModel


class PredictRequest(BaseModel):
    features: dict[str, Any]


class FeatureImpact(BaseModel):
    feature: str
    display_name: str
    value: Any
    impact: float


class PredictionExplanation(BaseModel):
    positive: list[FeatureImpact]
    negative: list[FeatureImpact]


class PredictionProbability(BaseModel):
    label: str
    label_vi: str
    probability: float


class PredictResponse(BaseModel):
    model_version: str
    feature_set_version: str
    predicted_label: str
    predicted_label_vi: str
    confidence: float
    probabilities: list[PredictionProbability]
    warning_flags: list[str]
    explanation: PredictionExplanation
    latency_ms: int


class ModelInfoResponse(BaseModel):
    model_version: str
    feature_set_version: str
    feature_count: int
    label_policy: str
    labels: list[dict[str, Any]]
    confidence_policy: dict[str, float]
    artifact_dir: str
