# HXAIB-XGB Career Guidance System

Hệ thống hỗ trợ định hướng nghề nghiệp ứng dụng Trí tuệ nhân tạo (AI) dành cho học sinh THPT. Kết hợp mô hình học máy **Hybrid XGBoost** và công nghệ **XAI (Explainable AI - SHAP)** để giải thích kết quả dự đoán.

Kiến trúc hệ thống bao gồm 3 module chính:
- **`model_service`**: API chạy AI Model (FastAPI).
- **`backend_django`**: Server API chính quản lý dữ liệu (Django).
- **`frontend`**: Giao diện người dùng (React + Vite).

---

## 1. Chạy Dự Án Bằng Docker Compose (Cách Nhanh Nhất)

Đây là cách khuyên dùng, Docker sẽ tự động thiết lập PostgreSQL, Model Service, Django và React.

```bash
docker compose up --build -d
```

Sau khi container chạy, truy cập:
- **Frontend**: `http://localhost:5173`
- **Backend API Docs**: `http://localhost:8000/api/docs/` (Nếu được cấu hình Swagger)
- **Adminer** (Quản lý DB): `http://localhost:5050` (Chạy bằng lệnh `docker compose --profile tools up -d adminer`)

---

## 2. Chạy Dự Án Local (Không Dùng Docker)

Nếu bạn muốn chạy trực tiếp mã nguồn trên máy (rất tốt cho việc debug/develop), bạn cần mở **3 cửa sổ Terminal riêng biệt** để chạy 3 dịch vụ.

> **Khuyến nghị:** Hãy sử dụng môi trường ảo như Conda (`conda activate ai_career_guidance`) hoặc venv trước khi chạy lệnh `pip install`.

### Terminal 1: Chạy Model Service (Cổng 8001)
```bash
cd model_service
pip install -r requirements.txt
python -m uvicorn main:app --reload --host 0.0.0.0 --port 8001
```

### Terminal 2: Chạy Backend Django (Cổng 8000)
Mặc định hệ thống sẽ dùng cơ sở dữ liệu **SQLite** (tạo file `data/career_guidance_django.db`). 
*Lưu ý: Nếu bạn muốn dùng PostgreSQL cài trên máy, hãy set biến môi trường `export DATABASE_URL=postgresql://user:pass@localhost:5432/db_name` trước khi chạy các lệnh dưới đây.*

```bash
cd backend_django
pip install -r requirements.txt psycopg2-binary
python manage.py migrate

# Tạo dữ liệu mẫu (RẤT QUAN TRỌNG ĐỂ CÓ TÀI KHOẢN ĐĂNG NHẬP)
python manage.py seed_demo

# Chạy server
python manage.py runserver 0.0.0.0:8000
```

### Terminal 3: Chạy Frontend (Cổng 5173)
```bash
cd frontend
npm install
npm run dev
```
Truy cập giao diện tại `http://localhost:5173` (hoặc cổng khác nếu 5173 bị trùng, Vite sẽ báo trên màn hình).

---

## 3. Tài Khoản Demo (Đăng Nhập)

Sau khi bạn chạy lệnh `python manage.py seed_demo`, hệ thống sẽ tự động tạo các tài khoản sau để bạn test:

| Vai trò (Role) | Email | Mật khẩu |
| --- | --- | --- |
| **Học sinh** | `student@example.com` | `student123` |
| **Giáo viên / Cố vấn** | `counselor@example.com` | `counselor123` |
| **Admin** | `admin@example.com` | `admin123` |

---

## 4. API & Artifact Đang Dùng

- **AI Artifact**: Phiên bản model đang được sử dụng lưu tại `ai/artifacts/xgb_extended_best_v2/pipeline.joblib`.
- **Lưu ý**: Kết quả của mô hình AI chỉ mang tính chất *công cụ hỗ trợ tư vấn*, cung cấp các chỉ báo tham khảo (thông qua SHAP value) chứ không phải là kết luận tuyệt đối thay thế con người.
