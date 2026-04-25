# AI Hướng Nghiệp – Career Guidance AI

Ứng dụng web dự đoán nhóm ngành nghề phù hợp dựa trên **25 đặc trưng** của học sinh/sinh viên, kết hợp với LLM (Gemini) để đưa ra tư vấn nghề nghiệp cá nhân hoá.

---

## Tính năng

| Tính năng | Chi tiết |
|---|---|
| **Dự đoán nhóm ngành** | RandomForest phân loại 4 nhóm: Kĩ thuật – Công nghệ, Nghệ thuật, Nghiệp vụ, Xã hội |
| **25 đặc trưng đầu vào** | Điểm học tập (9 môn), sở thích (5), kỹ năng (5), tính cách (2), hoàn cảnh & định hướng (4) |
| **Tư vấn AI** | Gemini LLM gợi ý ngành nghề cụ thể, kỹ năng cần phát triển, lộ trình học tập |
| **Giao diện** | Bootstrap 5, responsive, slider tương tác |
| **API JSON** | `POST /api/predict` – tích hợp frontend riêng |

---

## Cài đặt nhanh

```bash
# 1. Cài thư viện
pip install -r requirements.txt

# 2. (Tuỳ chọn) Cấu hình Gemini API
cp .env.example .env
# Chỉnh GEMINI_API_KEY trong file .env
# Lấy key miễn phí tại: https://aistudio.google.com/app/apikey

# 3. Chạy ứng dụng (tự động huấn luyện mô hình lần đầu)
python app.py
```

Truy cập: **http://localhost:5000**

---

## Cấu trúc dự án

```
AI_career_guidance/
├── app.py               # Flask application
├── generate_data.py     # Sinh dữ liệu huấn luyện tổng hợp
├── train_model.py       # Huấn luyện & lưu mô hình
├── requirements.txt
├── .env.example         # Mẫu biến môi trường
├── templates/
│   ├── index.html       # Form nhập 25 đặc trưng
│   └── result.html      # Kết quả dự đoán + tư vấn AI
├── models/              # File model (.pkl) – tự tạo khi chạy
└── data/                # Dữ liệu huấn luyện (.csv) – tự tạo khi chạy
```

---

## 25 Đặc trưng đầu vào

### Điểm học tập (0–10)
`diem_toan` · `diem_van` · `diem_ly` · `diem_hoa` · `diem_sinh` · `diem_su` · `diem_dia` · `diem_ngoai_ngu` · `diem_tin_hoc`

### Sở thích (1–5)
`so_thich_cong_nghe` · `so_thich_nghe_thuat` · `so_thich_xa_hoi` · `so_thich_kinh_doanh` · `so_thich_khoa_hoc`

### Kỹ năng (1–5)
`ky_nang_giao_tiep` · `ky_nang_lanh_dao` · `ky_nang_phan_tich` · `ky_nang_sang_tao` · `ky_nang_ky_thuat`

### Tính cách (1–5)
`tinh_cach_huong_ngoai` · `tinh_cach_to_chuc`

### Hoàn cảnh & định hướng (1–5)
`hoat_dong_ngoai_khoa` · `hoan_canh_kinh_te` · `muc_do_tu_hoc` · `lam_viec_nhom`

---

## 4 Nhóm ngành nghề đầu ra

| Nhãn | Nhóm ngành | Ví dụ nghề nghiệp |
|---|---|---|
| 0 | 🔧 Kĩ thuật – Công nghệ | Kỹ sư phần mềm, AI Engineer, Kỹ sư điện tử |
| 1 | 🎨 Nghệ thuật | Họa sĩ, Nhà thiết kế, Đạo diễn |
| 2 | 💼 Nghiệp vụ | Quản lý kinh doanh, Marketing, Luật sư |
| 3 | 🤝 Xã hội | Giáo viên, Nhà tâm lý học, Nhà báo |

---

## API

```bash
curl -X POST http://localhost:5000/api/predict \
  -H "Content-Type: application/json" \
  -d '{"diem_toan":8.5,"diem_van":6.0,...}'
```

**Phản hồi:**
```json
{
  "career_label": 0,
  "career_name": "Kĩ thuật - Công nghệ",
  "probabilities": {"Kĩ thuật - Công nghệ": 87.3, ...},
  "guidance": "## 1. Các ngành nghề cụ thể..."
}
```

---

## Công nghệ sử dụng

- **ML**: scikit-learn (RandomForestClassifier)
- **LLM**: Google Gemini 1.5 Flash (tuỳ chọn)
- **Web**: Flask 3
- **UI**: Bootstrap 5 + Bootstrap Icons

---

## Tài liệu và mô hình AI nghiên cứu

Nhánh này cũng bổ sung bộ tài liệu thiết kế hệ thống dự đoán nghề nghiệp có khả năng giải thích và pipeline AI XGBoost dùng dataset NCKH thật.

| File | Mục đích |
|---|---|
| `docs/00_SOURCE_ANALYSIS.md` | Phân tích dataset, notebook, metric và rủi ro kỹ thuật. |
| `docs/01_PROJECT_SPEC.md` | Đặc tả sản phẩm, người dùng, kiến trúc 5 lớp và workflow. |
| `docs/02_AI_MODEL_GUIDE.md` | Hướng dẫn AI pipeline: preprocessing, training, inference, XAI, artifact. |
| `docs/03_BACKEND_GUIDE.md` | Hướng dẫn backend FastAPI và contract API. |
| `docs/04_FRONTEND_GUIDE.md` | Hướng dẫn frontend, form khảo sát, dashboard và hiển thị XAI. |
| `docs/05_DATABASE_DESIGN.md` | Thiết kế PostgreSQL Hybrid Relational-JSON. |
| `docs/06_IMPLEMENTATION_ROADMAP.md` | Lộ trình triển khai MVP. |
| `docs/07_SYSTEM_ARCHITECTURE.md` | Kiến trúc tổng thể, C4/container, training và deployment. |
| `docs/08_SELECTED_FEATURES.md` | Danh sách 45 feature được chọn cho model tốt nhất. |

Model AI tốt nhất hiện tại:

- Version: `xgb_extended_best_v2`
- Artifact: `ai/artifacts/xgb_extended_best_v2/pipeline.joblib`
- Feature set: `notebook_top_45_v1`
- Thuật toán: `XGBClassifier`
- Test accuracy: `0.7695`
- Weighted F1: `0.7474`

Train lại model:

```powershell
.\.conda\python.exe -m ai.career_ai.train `
  --dataset "c:\Users\buiva\Downloads\archive\data_nckh_ver2.csv" `
  --output-dir "ai\artifacts" `
  --model-version "xgb_extended_best_v2" `
  --label-policy four_class `
  --selection-metric test_accuracy
```

Test inference:

```powershell
.\.conda\python.exe -m ai.career_ai.inference `
  --artifact-dir "ai\artifacts\xgb_extended_best_v2" `
  --sample-dataset "c:\Users\buiva\Downloads\archive\data_nckh_ver2.csv" `
  --row 0
```
