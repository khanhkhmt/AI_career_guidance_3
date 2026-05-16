from __future__ import annotations

from typing import Any

import httpx
from django.conf import settings

from common.exceptions import AppError


def predict(features: dict[str, Any]) -> dict[str, Any]:
    url = f"{settings.MODEL_SERVICE_URL}/internal/predict"
    try:
        response = httpx.post(
            url,
            json={"features": features},
            timeout=settings.MODEL_SERVICE_TIMEOUT,
        )
        response.raise_for_status()
        return response.json()
    except httpx.TimeoutException as exc:
        raise AppError(
            "MODEL_SERVICE_UNAVAILABLE",
            "Model service không phản hồi (timeout). Vui lòng thử lại sau.",
            503,
            {},
        ) from exc
    except httpx.ConnectError as exc:
        raise AppError(
            "MODEL_SERVICE_UNAVAILABLE",
            "Không thể kết nối đến model service.",
            503,
            {},
        ) from exc
    except httpx.HTTPStatusError as exc:
        detail: dict = {}
        try:
            detail = exc.response.json()
        except Exception:
            pass
        raise AppError(
            "PREDICTION_FAILED",
            "Model service trả về lỗi.",
            500,
            {"detail": detail},
        ) from exc
