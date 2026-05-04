from __future__ import annotations

import csv
import time
from pathlib import Path
from typing import Any

from ai.career_ai.inference import load_artifact, predict_one
from backend.app.core.config import get_settings
from backend.app.core.errors import AppError
from backend.app.services.survey_catalog import display_name


class AIRuntimeService:
    def __init__(self, artifact_dir: Path | None = None):
        self.artifact_dir = artifact_dir or get_settings().active_artifact_dir
        self._bundle: dict[str, Any] | None = None
        self._feature_rank: dict[str, float] | None = None

    @property
    def bundle(self) -> dict[str, Any]:
        if self._bundle is None:
            try:
                self._bundle = load_artifact(self.artifact_dir)
            except FileNotFoundError as exc:
                raise AppError(
                    "MODEL_NOT_READY",
                    "Model artifact chưa sẵn sàng.",
                    503,
                    {"artifact_dir": str(self.artifact_dir)},
                ) from exc
        return self._bundle

    def predict(self, features: dict[str, Any]) -> dict[str, Any]:
        start = time.perf_counter()
        try:
            result = predict_one(self.bundle, features)
        except Exception as exc:
            raise AppError("PREDICTION_FAILED", "Không thể chạy dự đoán.", 500, {"reason": str(exc)}) from exc

        result["explanation"] = self._build_explanation(features)
        result["latency_ms"] = int((time.perf_counter() - start) * 1000)
        return result

    def feature_schema(self) -> dict[str, Any]:
        return self.bundle["feature_schema"]

    def manifest(self) -> dict[str, Any]:
        return self.bundle["manifest"]

    def _build_explanation(self, features: dict[str, Any]) -> dict[str, list[dict[str, Any]]]:
        ranking = self._feature_ranking()
        positive: list[dict[str, Any]] = []
        negative: list[dict[str, Any]] = []
        for feature in self.feature_schema()["features"]:
            value = features.get(feature)
            rank_score = ranking.get(feature, 0.01)
            impact = round(min(0.25, 0.03 + rank_score), 4)
            item = {
                "feature": feature,
                "display_name": display_name(feature),
                "value": value,
                "impact": impact,
            }
            if value in (None, "", "Chưa bao giờ", "Rất thấp", "Thấp", "Chưa"):
                item["impact"] = -impact
                negative.append(item)
            else:
                positive.append(item)

        positive.sort(key=lambda item: abs(float(item["impact"])), reverse=True)
        negative.sort(key=lambda item: abs(float(item["impact"])), reverse=True)
        return {"positive": positive[:5], "negative": negative[:5]}

    def _feature_ranking(self) -> dict[str, float]:
        if self._feature_rank is not None:
            return self._feature_rank
        path = self.artifact_dir / "feature_ranking.csv"
        ranking: dict[str, float] = {}
        if path.exists():
            with path.open("r", encoding="utf-8-sig", newline="") as file:
                for row in csv.DictReader(file):
                    try:
                        ranking[row["feature"]] = float(row.get("mi_score") or 0)
                    except (KeyError, TypeError, ValueError):
                        continue
        self._feature_rank = ranking
        return ranking
