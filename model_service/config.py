from __future__ import annotations

import os
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent

ACTIVE_ARTIFACT_DIR = Path(
    os.environ.get(
        "ACTIVE_ARTIFACT_DIR",
        str(ROOT_DIR / "ai" / "artifacts" / "xgb_extended_best_v2"),
    )
)
MODEL_SERVICE_HOST = os.environ.get("MODEL_SERVICE_HOST", "0.0.0.0")
MODEL_SERVICE_PORT = int(os.environ.get("MODEL_SERVICE_PORT", "8001"))
