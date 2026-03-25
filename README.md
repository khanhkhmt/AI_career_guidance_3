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
