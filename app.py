"""
Ứng dụng Flask – Hướng dẫn nghề nghiệp bằng AI.

Luồng xử lý:
  1. Người dùng nhập 25 đặc trưng qua form HTML.
  2. Mô hình RandomForest dự đoán nhóm ngành nghề (0-3).
  3. Gemini LLM tạo tư vấn cá nhân hoá dựa trên điểm số và nhóm ngành.
  4. Kết quả hiển thị trên trang web.
"""

import os
import secrets
import markdown as _md
from flask import Flask, render_template, request, jsonify
from markupsafe import Markup

from dotenv import load_dotenv

load_dotenv()

# ---------------------------------------------------------------------------
# Feature & career-group definitions (shared with generate_data / train_model)
# ---------------------------------------------------------------------------
FEATURES = [
    "diem_toan", "diem_van", "diem_ly", "diem_hoa", "diem_sinh",
    "diem_su", "diem_dia", "diem_ngoai_ngu", "diem_tin_hoc",
    "so_thich_cong_nghe", "so_thich_nghe_thuat", "so_thich_xa_hoi",
    "so_thich_kinh_doanh", "so_thich_khoa_hoc",
    "ky_nang_giao_tiep", "ky_nang_lanh_dao", "ky_nang_phan_tich",
    "ky_nang_sang_tao", "ky_nang_ky_thuat",
    "tinh_cach_huong_ngoai", "tinh_cach_to_chuc",
    "hoat_dong_ngoai_khoa", "hoan_canh_kinh_te",
    "muc_do_tu_hoc", "lam_viec_nhom",
]

FEATURE_LABELS = {
    "diem_toan":            "Điểm Toán",
    "diem_van":             "Điểm Ngữ văn",
    "diem_ly":              "Điểm Vật lý",
    "diem_hoa":             "Điểm Hóa học",
    "diem_sinh":            "Điểm Sinh học",
    "diem_su":              "Điểm Lịch sử",
    "diem_dia":             "Điểm Địa lý",
    "diem_ngoai_ngu":       "Điểm Ngoại ngữ",
    "diem_tin_hoc":         "Điểm Tin học",
    "so_thich_cong_nghe":   "Sở thích Công nghệ",
    "so_thich_nghe_thuat":  "Sở thích Nghệ thuật",
    "so_thich_xa_hoi":      "Sở thích hoạt động Xã hội",
    "so_thich_kinh_doanh":  "Sở thích Kinh doanh",
    "so_thich_khoa_hoc":    "Sở thích Khoa học / Nghiên cứu",
    "ky_nang_giao_tiep":    "Kỹ năng Giao tiếp",
    "ky_nang_lanh_dao":     "Kỹ năng Lãnh đạo",
    "ky_nang_phan_tich":    "Kỹ năng Phân tích logic",
    "ky_nang_sang_tao":     "Kỹ năng Sáng tạo",
    "ky_nang_ky_thuat":     "Kỹ năng Kỹ thuật",
    "tinh_cach_huong_ngoai":"Tính cách Hướng ngoại",
    "tinh_cach_to_chuc":    "Tính cách Có tổ chức",
    "hoat_dong_ngoai_khoa": "Mức độ Hoạt động ngoại khóa",
    "hoan_canh_kinh_te":    "Hoàn cảnh kinh tế gia đình",
    "muc_do_tu_hoc":        "Mức độ Tự học",
    "lam_viec_nhom":        "Khả năng Làm việc nhóm",
}

CAREER_GROUPS = {
    0: "Kĩ thuật - Công nghệ",
    1: "Nghệ thuật",
    2: "Nghiệp vụ",
    3: "Xã hội",
}

CAREER_ICONS = {
    0: "🔧",
    1: "🎨",
    2: "💼",
    3: "🤝",
}

CAREER_COLORS = {
    0: "primary",
    1: "warning",
    2: "success",
    3: "info",
}

# ---------------------------------------------------------------------------
# Flask app setup
# ---------------------------------------------------------------------------
app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", secrets.token_hex(32))

# ---------------------------------------------------------------------------
# Lazy-load model (train on first request if model file absent)
# ---------------------------------------------------------------------------
_model = None


def get_model():
    global _model
    if _model is None:
        from train_model import load_model
        _model = load_model()
    return _model


# ---------------------------------------------------------------------------
# LLM guidance
# ---------------------------------------------------------------------------

def _build_prompt(feature_values: dict, career_label: int, probabilities: list) -> str:
    career_name = CAREER_GROUPS[career_label]
    prob_str = ", ".join(
        f"{CAREER_GROUPS[i]}: {p*100:.1f}%"
        for i, p in enumerate(probabilities)
    )

    scores_block = "\n".join(
        f"  - {FEATURE_LABELS[k]}: {v}"
        for k, v in feature_values.items()
    )

    return f"""Bạn là chuyên gia tư vấn hướng nghiệp tại Việt Nam. Dựa trên hồ sơ học sinh dưới đây, hãy đưa ra lời tư vấn nghề nghiệp chi tiết, thực tế và khích lệ.

**Kết quả phân tích hồ sơ:**
- Nhóm ngành nghề phù hợp nhất: **{career_name}**
- Xác suất từng nhóm: {prob_str}

**Thông tin đầu vào (25 đặc trưng):**
{scores_block}

---
Hãy trả lời theo cấu trúc sau (dùng tiếng Việt, trình bày rõ ràng):

## 1. Các ngành nghề cụ thể phù hợp
Liệt kê 5-7 nghề nghiệp cụ thể trong nhóm **{career_name}** phù hợp với hồ sơ này, kèm giải thích ngắn gọn tại sao phù hợp.

## 2. Điểm mạnh nổi bật
Phân tích 3-4 điểm mạnh nổi bật từ hồ sơ.

## 3. Kỹ năng & kiến thức cần phát triển
Chỉ ra 4-5 kỹ năng hoặc kiến thức quan trọng cần rèn luyện thêm để thành công trong nhóm ngành này.

## 4. Lộ trình học tập đề xuất
Gợi ý lộ trình học tập cụ thể: khối thi, trường đại học / cao đẳng phù hợp tại Việt Nam, các chứng chỉ hoặc khoá học bổ sung hữu ích.

## 5. Lời khuyên cá nhân hoá
Viết 2-3 câu lời khuyên truyền cảm hứng, phù hợp với hoàn cảnh và điểm số cụ thể của học sinh này.
"""


def get_llm_guidance(feature_values: dict, career_label: int, probabilities: list) -> str:
    """Gọi Gemini API để tạo tư vấn nghề nghiệp.

    Nếu GEMINI_API_KEY chưa được cấu hình, trả về tư vấn mẫu.
    """
    api_key = os.getenv("GEMINI_API_KEY", "")

    if not api_key or api_key == "your_gemini_api_key_here":
        return _fallback_guidance(career_label, probabilities, feature_values)

    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-1.5-flash")
        prompt = _build_prompt(feature_values, career_label, probabilities)
        response = model.generate_content(prompt)
        return response.text
    except Exception as exc:
        app.logger.warning("Gemini API error: %s – falling back to template.", exc)
        return _fallback_guidance(career_label, probabilities, feature_values)


def _fallback_guidance(career_label: int, probabilities: list, feature_values: dict) -> str:
    """Tư vấn mẫu khi không có kết nối LLM."""
    career_name = CAREER_GROUPS[career_label]

    careers_map = {
        0: [
            "Kỹ sư phần mềm / lập trình viên",
            "Kỹ sư điện tử – viễn thông",
            "Chuyên gia An ninh mạng",
            "Kỹ sư trí tuệ nhân tạo / Data Scientist",
            "Kỹ sư cơ khí – tự động hóa",
            "Nhà phát triển game",
            "Kỹ sư xây dựng / kiến trúc sư",
        ],
        1: [
            "Họa sĩ / Nhà thiết kế đồ họa",
            "Nhà thiết kế thời trang",
            "Diễn viên / Đạo diễn",
            "Nhạc sĩ / Ca sĩ",
            "Nhiếp ảnh gia / Quay phim",
            "Nhà thiết kế nội thất",
            "Biên kịch / Nhà văn sáng tạo",
        ],
        2: [
            "Nhà quản lý kinh doanh / CEO",
            "Chuyên viên marketing / truyền thông",
            "Luật sư / Chuyên viên pháp lý",
            "Kế toán / Kiểm toán viên",
            "Chuyên viên tài chính – ngân hàng",
            "Nhà quản lý nhân sự (HR)",
            "Doanh nhân / Khởi nghiệp",
        ],
        3: [
            "Giáo viên / Giảng viên",
            "Nhà tâm lý học / Tư vấn tâm lý",
            "Nhân viên xã hội",
            "Bác sĩ / Y tá / Điều dưỡng",
            "Nhà báo / Phóng viên",
            "Cán bộ ngoại giao / Quan hệ quốc tế",
            "Chuyên viên môi trường / bền vững",
        ],
    }

    skills_map = {
        0: ["Lập trình (Python, Java, C++)", "Toán học và giải tích", "Tư duy hệ thống", "Kỹ năng debug và giải quyết vấn đề", "Tiếng Anh kỹ thuật"],
        1: ["Phần mềm thiết kế (Photoshop, Illustrator)", "Lý thuyết màu sắc và bố cục", "Kỹ năng thuyết trình tác phẩm", "Xây dựng portfolio cá nhân", "Mạng xã hội sáng tạo"],
        2: ["Kỹ năng thương lượng và đàm phán", "Phân tích dữ liệu kinh doanh", "Quản lý dự án (PMP, Agile)", "Ngoại ngữ (Anh, Nhật, Trung...)", "Kỹ năng thuyết trình"],
        3: ["Kỹ năng lắng nghe và đồng cảm", "Nghiên cứu và phân tích xã hội", "Kỹ năng viết báo cáo", "Ngoại ngữ và giao tiếp đa văn hóa", "Quản lý cảm xúc"],
    }

    universities_map = {
        0: "Đại học Bách Khoa (Hà Nội / TP.HCM), Đại học Công nghệ – ĐHQG Hà Nội, Đại học FPT, Đại học Khoa học Tự nhiên",
        1: "Đại học Mỹ thuật Công nghiệp, Đại học Kiến trúc, Đại học Sân khấu – Điện ảnh, Đại học Văn hóa Nghệ thuật Quân đội",
        2: "Đại học Kinh tế Quốc dân, Đại học Ngoại thương, Đại học Kinh tế TP.HCM, Học viện Tài chính, Học viện Ngân hàng",
        3: "Đại học Khoa học Xã hội & Nhân văn, Học viện Báo chí & Tuyên truyền, Đại học Sư phạm, Học viện Ngoại giao",
    }

    career_list = "\n".join(f"- {c}" for c in careers_map[career_label])
    skills_list = "\n".join(f"- {s}" for s in skills_map[career_label])

    top_scores = sorted(
        [(FEATURE_LABELS[k], v) for k, v in feature_values.items() if k.startswith("diem_")],
        key=lambda x: -x[1],
    )[:3]
    top_score_str = ", ".join(f"{name} ({val})" for name, val in top_scores)

    return f"""## 1. Các ngành nghề cụ thể phù hợp

Dựa trên hồ sơ của bạn, nhóm **{career_name}** mang lại nhiều cơ hội phù hợp:

{career_list}

---

## 2. Điểm mạnh nổi bật

Bạn có điểm số học tập nổi bật ở: **{top_score_str}**, đây là nền tảng vững chắc để phát triển trong nhóm ngành này.

---

## 3. Kỹ năng & kiến thức cần phát triển

{skills_list}

---

## 4. Lộ trình học tập đề xuất

Một số trường đại học / cao đẳng phù hợp tại Việt Nam:
**{universities_map[career_label]}**

Bên cạnh đó, hãy tích cực tham gia các khoá học trực tuyến (Coursera, edX, Udemy) và các chương trình thực tập sớm để tích lũy kinh nghiệm thực tế.

---

## 5. Lời khuyên cá nhân hoá

Hồ sơ của bạn cho thấy tiềm năng rõ ràng trong nhóm **{career_name}**. Hãy tiếp tục đầu tư vào điểm mạnh và chủ động tham gia các hoạt động ngoại khóa để mở rộng kỹ năng mềm. Con đường sự nghiệp thành công bắt đầu từ những bước nhỏ – hãy kiên trì và không ngừng học hỏi!

> *Lưu ý: Để nhận tư vấn chi tiết hơn từ AI, vui lòng cấu hình GEMINI_API_KEY trong file `.env`.*
"""


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html", features=FEATURES, feature_labels=FEATURE_LABELS)


@app.route("/predict", methods=["POST"])
def predict():
    try:
        feature_values = {}
        errors = []

        # Parse academic scores (0 – 10)
        score_features = FEATURES[:9]
        for feat in score_features:
            val = request.form.get(feat, "")
            try:
                fval = float(val)
                if not (0.0 <= fval <= 10.0):
                    errors.append(f"{FEATURE_LABELS[feat]} phải nằm trong khoảng 0 – 10.")
                feature_values[feat] = round(fval, 1)
            except (ValueError, TypeError):
                errors.append(f"{FEATURE_LABELS[feat]} không hợp lệ.")
                feature_values[feat] = 5.0

        # Parse scale features (1 – 5)
        scale_features = FEATURES[9:]
        for feat in scale_features:
            val = request.form.get(feat, "")
            try:
                ival = int(val)
                if not (1 <= ival <= 5):
                    errors.append(f"{FEATURE_LABELS[feat]} phải nằm trong khoảng 1 – 5.")
                feature_values[feat] = max(1, min(5, ival))
            except (ValueError, TypeError):
                errors.append(f"{FEATURE_LABELS[feat]} không hợp lệ.")
                feature_values[feat] = 3

        if errors:
            return render_template(
                "index.html",
                features=FEATURES,
                feature_labels=FEATURE_LABELS,
                errors=errors,
                prev_values=feature_values,
            )

        # Predict
        import numpy as np
        X = np.array([[feature_values[f] for f in FEATURES]])
        model = get_model()
        prediction = int(model.predict(X)[0])
        probabilities = model.predict_proba(X)[0].tolist()

        # LLM guidance (render markdown to HTML server-side)
        guidance_md = get_llm_guidance(feature_values, prediction, probabilities)
        guidance_html = Markup(_md.markdown(guidance_md, extensions=["extra"]))

        return render_template(
            "result.html",
            career_label=prediction,
            career_name=CAREER_GROUPS[prediction],
            career_icon=CAREER_ICONS[prediction],
            career_color=CAREER_COLORS[prediction],
            probabilities={CAREER_GROUPS[i]: round(p * 100, 1) for i, p in enumerate(probabilities)},
            guidance=guidance_html,
            feature_values=feature_values,
            feature_labels=FEATURE_LABELS,
        )

    except Exception as exc:
        app.logger.exception("Lỗi khi dự đoán: %s", exc)
        return render_template(
            "index.html",
            features=FEATURES,
            feature_labels=FEATURE_LABELS,
            errors=[f"Đã xảy ra lỗi hệ thống: {exc}"],
        ), 500


@app.route("/api/predict", methods=["POST"])
def api_predict():
    """JSON endpoint – hữu ích khi tích hợp với frontend riêng."""
    try:
        data = request.get_json(force=True) or {}
        feature_values = {}
        for feat in FEATURES:
            feature_values[feat] = float(data.get(feat, 0))

        import numpy as np
        X = np.array([[feature_values[f] for f in FEATURES]])
        model = get_model()
        prediction = int(model.predict(X)[0])
        probabilities = model.predict_proba(X)[0].tolist()
        guidance = get_llm_guidance(feature_values, prediction, probabilities)

        return jsonify({
            "career_label": prediction,
            "career_name": CAREER_GROUPS[prediction],
            "probabilities": {CAREER_GROUPS[i]: round(p * 100, 1) for i, p in enumerate(probabilities)},
            "guidance": guidance,
        })
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


# ---------------------------------------------------------------------------
# Entry point
# ---------------------------------------------------------------------------
if __name__ == "__main__":
    # Ensure model is ready before accepting requests
    get_model()
    debug_mode = os.getenv("FLASK_ENV", "production").lower() == "development"
    app.run(debug=debug_mode, host="0.0.0.0", port=5000)
