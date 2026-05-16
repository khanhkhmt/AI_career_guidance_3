from __future__ import annotations

import sys
import time
from pathlib import Path
from typing import Any

# Ensure repo root is importable so `ai.career_ai` resolves
_ROOT = Path(__file__).resolve().parent.parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from ai.career_ai.inference import load_artifact, predict_one  # noqa: E402

from model_service.services.explanation_service import ExplanationService  # noqa: E402


class InferenceService:
    def __init__(self, artifact_dir: Path) -> None:
        self._artifact_dir = artifact_dir
        self._bundle: dict[str, Any] | None = None
        self._explanation_svc: ExplanationService | None = None

    @property
    def bundle(self) -> dict[str, Any]:
        if self._bundle is None:
            self._bundle = load_artifact(self._artifact_dir)
        return self._bundle

    @property
    def explanation_svc(self) -> ExplanationService:
        if self._explanation_svc is None:
            self._explanation_svc = ExplanationService(self._artifact_dir)
        return self._explanation_svc

    def predict(self, features: dict[str, Any]) -> dict[str, Any]:
        start = time.perf_counter()
        result = predict_one(self.bundle, features)
        result["explanation"] = self.explanation_svc.build(features, self.bundle["feature_schema"])
        result["latency_ms"] = int((time.perf_counter() - start) * 1000)
        return result

    def feature_schema(self) -> dict[str, Any]:
        return self.bundle["feature_schema"]

    def manifest(self) -> dict[str, Any]:
        return self.bundle["manifest"]
