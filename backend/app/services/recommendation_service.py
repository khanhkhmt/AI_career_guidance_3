from __future__ import annotations

from backend.app.schemas.prediction import PredictionRead


CAREER_PATHS = {
    "engineering_technology": ["Kĩ thuật phần mềm", "Khoa học dữ liệu", "Điện tử - tự động hóa"],
    "social": ["Sư phạm", "Tâm lý học", "Truyền thông - báo chí", "Công tác xã hội"],
    "management": ["Quản trị kinh doanh", "Marketing", "Tài chính", "Quản trị nhân sự"],
    "clerical_office": ["Kế toán", "Kiểm toán", "Hành chính văn phòng", "Thư ký"],
}


class RecommendationService:
    def build(self, prediction: PredictionRead) -> str:
        careers = CAREER_PATHS.get(prediction.predicted_label, ["Các ngành liên quan"])
        warnings = ""
        if prediction.warning_flags:
            warnings = (
                "Kết quả đang có tín hiệu chưa thật rõ, nên trao đổi thêm với cố vấn trước khi ra quyết định.\n\n"
            )
        top_factors = ", ".join(item.display_name for item in prediction.explanation.positive[:3])
        return (
            f"{warnings}"
            f"Mô hình đang nghiêng về nhóm {prediction.predicted_label_vi} "
            f"với độ tin cậy {prediction.confidence * 100:.1f}%.\n\n"
            f"Các hướng ngành có thể tìm hiểu: {', '.join(careers)}.\n\n"
            f"Yếu tố nổi bật trong hồ sơ: {top_factors or 'chưa đủ dữ liệu giải thích'}.\n\n"
            "Gợi ý phát triển: củng cố môn học liên quan, tham gia dự án/thực tập ngắn, "
            "xây dựng portfolio hoặc nhật ký trải nghiệm nghề nghiệp, và chuẩn bị câu hỏi cụ thể để trao đổi với cố vấn."
        )
