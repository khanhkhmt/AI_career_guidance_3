from __future__ import annotations

import sys
from pathlib import Path

# Ensure repo root is on sys.path so `ai.career_ai` and `model_service` resolve
_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from fastapi import FastAPI  # noqa: E402

from model_service.api.routes import router  # noqa: E402
import model_service.config as cfg  # noqa: E402

app = FastAPI(
    title="HXAIB Career Guidance — Model Service",
    description="Internal model-serving API. Not exposed to end users.",
    docs_url=None,
    redoc_url=None,
)

app.include_router(router)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(
        "model_service.main:app",
        host=cfg.MODEL_SERVICE_HOST,
        port=cfg.MODEL_SERVICE_PORT,
        reload=False,
    )
