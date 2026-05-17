from __future__ import annotations

from typing import Any

# Kept as Vietnamese-only — these strings feed the legacy ``recommendation``
# prose returned for backwards compatibility. Localized career-path display
# now lives in the frontend i18n bundle (``prediction.careerPaths.*``) and is
# rendered from ``recommendation_payload.predicted_label`` instead.
CAREER_PATHS: dict[str, list[str]] = {
    "engineering_technology": ["Kĩ thuật phần mềm", "Khoa học dữ liệu", "Điện tử - tự động hóa"],
    "social": ["Sư phạm", "Tâm lý học", "Truyền thông - báo chí", "Công tác xã hội"],
    "management": ["Quản trị kinh doanh", "Marketing", "Tài chính", "Quản trị nhân sự"],
    "clerical_office": ["Kế toán", "Kiểm toán", "Hành chính văn phòng", "Thư ký"],
}


def _top_factor_keys(prediction: dict[str, Any], limit: int = 3) -> list[str]:
    explanation = prediction.get("explanation") or {}
    positive = explanation.get("positive") or []
    keys: list[str] = []
    for item in positive[:limit]:
        if not isinstance(item, dict):
            continue
        key = item.get("feature")
        if isinstance(key, str) and key:
            keys.append(key)
    return keys


def _top_factor_display_names(prediction: dict[str, Any], limit: int = 3) -> list[str]:
    explanation = prediction.get("explanation") or {}
    positive = explanation.get("positive") or []
    names: list[str] = []
    for item in positive[:limit]:
        if not isinstance(item, dict):
            continue
        name = item.get("display_name")
        if isinstance(name, str) and name:
            names.append(name)
    return names


class RecommendationService:
    """Returns both a structured payload (Phase-2 frontend renderer) and the
    legacy VI prose (Phase-1 clients / fallback) for the same prediction."""

    def build(self, prediction: dict[str, Any]) -> tuple[str, dict[str, Any]]:
        predicted_label: str = prediction.get("predicted_label", "") or ""
        confidence: float = float(prediction.get("confidence", 0) or 0)
        warning_flags = prediction.get("warning_flags") or []
        has_warnings = bool(warning_flags)
        top_factor_keys = _top_factor_keys(prediction)

        payload = {
            "predicted_label": predicted_label,
            "confidence": confidence,
            "has_warnings": has_warnings,
            "warning_flags": list(warning_flags) if isinstance(warning_flags, list) else [],
            "top_factor_keys": top_factor_keys,
        }

        prose = self._build_legacy_prose(prediction)
        return prose, payload

    def _build_legacy_prose(self, prediction: dict[str, Any]) -> str:
        predicted_label: str = prediction.get("predicted_label", "") or ""
        predicted_label_vi: str = prediction.get("predicted_label_vi", "") or ""
        confidence: float = float(prediction.get("confidence", 0) or 0)
        warning_flags = prediction.get("warning_flags") or []

        careers = CAREER_PATHS.get(predicted_label, ["Các ngành liên quan"])
        warnings = ""
        if warning_flags:
            warnings = (
                "Kết quả đang có tín hiệu chưa thật rõ, nên trao đổi thêm với cố vấn trước khi ra quyết định.\n\n"
            )
        top_factors = ", ".join(_top_factor_display_names(prediction))
        return (
            f"{warnings}"
            f"Mô hình đang nghiêng về nhóm {predicted_label_vi} "
            f"với độ tin cậy {confidence * 100:.1f}%.\n\n"
            f"Các hướng ngành có thể tìm hiểu: {', '.join(careers)}.\n\n"
            f"Yếu tố nổi bật trong hồ sơ: {top_factors or 'chưa đủ dữ liệu giải thích'}.\n\n"
            "Gợi ý phát triển: củng cố môn học liên quan, tham gia dự án/thực tập ngắn, "
            "xây dựng portfolio hoặc nhật ký trải nghiệm nghề nghiệp, và chuẩn bị câu hỏi cụ thể để trao đổi với cố vấn."
        )
