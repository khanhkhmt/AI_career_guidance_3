from __future__ import annotations

from typing import Any

CAREER_PATHS: dict[str, list[str]] = {
    "engineering_technology": ["Kĩ thuật phần mềm", "Khoa học dữ liệu", "Điện tử - tự động hóa"],
    "social": ["Sư phạm", "Tâm lý học", "Truyền thông - báo chí", "Công tác xã hội"],
    "management": ["Quản trị kinh doanh", "Marketing", "Tài chính", "Quản trị nhân sự"],
    "clerical_office": ["Kế toán", "Kiểm toán", "Hành chính văn phòng", "Thư ký"],
}


class RecommendationService:
    def build(self, prediction: dict[str, Any]) -> str:
        predicted_label: str = prediction.get("predicted_label", "")
        predicted_label_vi: str = prediction.get("predicted_label_vi", "")
        confidence: float = float(prediction.get("confidence", 0))
        warning_flags: list = prediction.get("warning_flags", [])
        explanation: dict = prediction.get("explanation", {})
        positive_factors: list[dict] = explanation.get("positive", [])

        careers = CAREER_PATHS.get(predicted_label, ["Các ngành liên quan"])
        warnings = ""
        if warning_flags:
            warnings = (
                "Kết quả đang có tín hiệu chưa thật rõ, nên trao đổi thêm với cố vấn trước khi ra quyết định.\n\n"
            )
        top_factors = ", ".join(
            item.get("display_name", "") for item in positive_factors[:3]
        )
        return (
            f"{warnings}"
            f"Mô hình đang nghiêng về nhóm {predicted_label_vi} "
            f"với độ tin cậy {confidence * 100:.1f}%.\n\n"
            f"Các hướng ngành có thể tìm hiểu: {', '.join(careers)}.\n\n"
            f"Yếu tố nổi bật trong hồ sơ: {top_factors or 'chưa đủ dữ liệu giải thích'}.\n\n"
            "Gợi ý phát triển: củng cố môn học liên quan, tham gia dự án/thực tập ngắn, "
            "xây dựng portfolio hoặc nhật ký trải nghiệm nghề nghiệp, và chuẩn bị câu hỏi cụ thể để trao đổi với cố vấn."
        )
