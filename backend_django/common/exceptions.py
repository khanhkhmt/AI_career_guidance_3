from __future__ import annotations

from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import exception_handler


class AppError(Exception):
    def __init__(
        self,
        code: str,
        message: str,
        status_code: int = 400,
        details: dict | None = None,
    ) -> None:
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details: dict = details or {}
        super().__init__(message)


def _error_envelope(code: str, message: str, details: dict | None = None, http_status: int = 400) -> Response:
    return Response(
        {"error": {"code": code, "message": message, "details": details or {}}},
        status=http_status,
    )


def _extract_message(data) -> str:
    """Pull the first human-readable string out of a DRF error payload."""
    if isinstance(data, str):
        return data
    if isinstance(data, list):
        return _extract_message(data[0]) if data else "Yêu cầu không hợp lệ."
    if isinstance(data, dict):
        # Prefer non_field_errors, then detail, then first key
        for key in ("non_field_errors", "detail"):
            if key in data:
                return _extract_message(data[key])
        first = next(iter(data.values()), "Yêu cầu không hợp lệ.")
        return _extract_message(first)
    return str(data)


def app_exception_handler(exc: Exception, context: dict) -> Response | None:
    if isinstance(exc, AppError):
        return _error_envelope(exc.code, exc.message, exc.details, exc.status_code)

    response = exception_handler(exc, context)
    if response is None:
        return None

    data = response.data
    default_code = getattr(exc, "default_code", None) or "ERROR"
    code = default_code.upper()

    if isinstance(data, dict) and "detail" in data:
        return _error_envelope(code, str(data["detail"]), {}, response.status_code)

    # Validation errors from serializers (non_field_errors, field errors, etc.)
    message = _extract_message(data)
    return _error_envelope("VALIDATION_ERROR", message, {}, response.status_code)
