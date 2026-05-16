# Mô Tả Dự Án: HXAIB-XGB Career Guidance System
*(Tài liệu phân tích kiến trúc chi tiết dành cho Lập trình viên & AI Agents)*

## 1. Tổng quan hệ thống (System Overview)
**HXAIB-XGB** là hệ thống hỗ trợ định hướng nghề nghiệp ứng dụng Trí tuệ nhân tạo (AI). Hệ thống sử dụng mô hình học máy **Hybrid XGBoost** kết hợp với công nghệ **XAI (Explainable AI - SHAP)** để không chỉ dự đoán nhóm ngành phù hợp mà còn giải thích lý do cho dự đoán đó.

Kiến trúc dự án ban đầu là FastAPI Monolith, nhưng hiện tại **đã được refactor thành kiến trúc Microservices / Phân tán** với 3 cụm module chính:
1. **Frontend**: Giao diện người dùng (React + Vite).
2. **Main Backend**: API quản lý dữ liệu và logic nghiệp vụ chính (Django REST Framework).
3. **Model Service**: Dịch vụ độc lập chạy AI Model (FastAPI).

---

## 2. Phân Tích Cấu Trúc Thư Mục Chi Tiết (File-by-file Analysis)

### 2.1. Lớp Trí Tuệ Nhân Tạo (Thư mục `ai/`)
Lớp này hoàn toàn độc lập, chứa mã nguồn huấn luyện mô hình (Training Pipeline) và định nghĩa các bộ tính năng (Features).
- `ai/career_ai/constants.py`: Định nghĩa danh sách các khối thi, môn học, kỹ năng, và các nhóm ngành nghề đầu ra. Chứa schema cố định để map dữ liệu.
- `ai/career_ai/data.py`: Các script tiền xử lý dữ liệu thô (ETL) để chuẩn bị cho quá trình huấn luyện.
- `ai/career_ai/train.py`: Chứa pipeline huấn luyện mô hình XGBoost. Pipeline này sẽ tự động hóa việc chia tập train/test, cross-validation, tìm tham số tối ưu (Hyperparameter tuning) và lưu ra file `.joblib`.
- `ai/career_ai/inference.py`: Chứa class/hàm nhận feature đầu vào, tải model (`.joblib`), chạy dự đoán (`predict_proba`) và sử dụng thư viện SHAP để trích xuất độ quan trọng của từng feature (Explainable AI).
- `ai/artifacts/`: Nơi lưu các model weights sau khi train (VD: `xgb_extended_best_v2/pipeline.joblib`). **Không được sửa xóa bằng tay**.

### 2.2. Lớp Model Service (Thư mục `model_service/`)
Do các thư viện AI (xgboost, shap, scikit-learn) rất nặng và dễ đụng độ thư viện, nên nó được tách riêng thành một Microservice độc lập viết bằng **FastAPI** (chạy ở cổng `8001`).
- `model_service/main.py`: Entry point của FastAPI, đăng ký các routers và cấu hình CORS/Healthcheck.
- `model_service/config.py`: Đọc cấu hình môi trường (ví dụ đường dẫn tới thư mục `artifacts` chứa model).
- `model_service/schemas.py`: Định nghĩa Pydantic Models để validate dữ liệu đầu vào (từ Django gọi sang) và định dạng kết quả JSON trả về.
- `model_service/api/routes.py`: Chứa API endpoints (thường là `POST /predict`), nhận payload, chuyển tiếp xuống Services.
- `model_service/services/inference_service.py` & `explanation_service.py`: Cầu nối trực tiếp gọi các hàm từ thư mục `ai/career_ai/inference.py`.

### 2.3. Lớp Backend API (Thư mục `backend_django/`)
Hệ thống chính quản lý người dùng, bài khảo sát và lịch sử dự đoán. Chạy bằng **Django REST Framework** (port `8000`). Database ưu tiên PostgreSQL.
- `backend_django/manage.py`: Script quản lý của Django (chạy server, migrate database).
- `backend_django/config/`:
  - `settings.py`: Cấu hình toàn bộ dự án (Database, JWT Token, CORS, kết nối tới `model_service` qua biến môi trường `MODEL_SERVICE_URL`).
  - `urls.py`: File định tuyến tổng (Root Router) trỏ tới các apps con.
- `backend_django/common/exceptions.py`: Xử lý lỗi toàn cục (Custom Error Handler) để trả về JSON chuẩn.
- `backend_django/apps/`: Chứa các module nghiệp vụ nhỏ (Django Apps):
  - **`accounts/`**: Xử lý đăng nhập, cấp JWT Token, phân quyền (User, Student, Counselor, Admin). File `models.py` lưu thông tin User. File `views.py` xử lý logic Auth.
  - **`students/`**: Chứa API liên quan đến quản lý profile học sinh.
  - **`surveys/`**: Quản lý bộ câu hỏi khảo sát. Câu hỏi được lưu dạng động trong database.
  - **`predictions/`**: Trái tim của Backend.
    - `model_client.py`: Class chuyên làm nhiệm vụ gửi HTTP Request (qua thư viện `httpx` hoặc `requests`) tới **Model Service (8001)** để xin dự đoán.
    - `services.py`: Nhận câu trả lời khảo sát từ Frontend -> Map thành Input Schema của AI -> Gọi `model_client` -> Nhận kết quả XAI -> Phân tích và lưu vào DB.
    - `models.py`: Bảng `PredictionResult` để lưu lịch sử, lưu XAI dưới định dạng `JSONB` để dễ query.
    - `management/commands/seed_demo.py`: Script dùng lệnh `python manage.py seed_demo` để tự động tạo tài khoản giả lập và dữ liệu mẫu.
  - **`recommendations/`**: Service để ánh xạ nhóm ngành dự đoán ra các trường Đại học phù hợp.
  - **`dashboard/`**: Thống kê cho giáo viên (Counselor) xem tình hình học sinh.

### 2.4. Lớp Frontend (Thư mục `frontend/`)
Giao diện người dùng viết bằng **React + TypeScript + Vite** (port `5173/5174`). Giao tiếp với `backend_django` qua cổng 8000.
- `frontend/vite.config.ts`: Cấu hình build.
- `frontend/src/App.tsx` & `main.tsx`: Root Component, cấu hình React Router, React Context (Quản lý trạng thái đăng nhập).
- `frontend/src/api/client.ts`: File cấu hình `axios` instance, tự động gắn JWT Token (`Authorization: Bearer <token>`) vào mọi request gọi lên Django.
- `frontend/src/api/*.api.ts`: Các file định nghĩa hàm call API (ví dụ `predictions.api.ts` sẽ gọi `POST /api/v1/predictions`).
- `frontend/src/features/`: Chứa các chức năng chính:
  - `auth/`: Giao diện Login.
  - `survey/SurveyWizard.tsx`: Form đa bước (Wizard) hiển thị câu hỏi khảo sát cho học sinh. Khi submit sẽ gọi API.
  - `prediction-result/PredictionResultView.tsx`: Trang hiển thị biểu đồ phân tích nghề nghiệp và diễn giải nguyên nhân (dùng Recharts hoặc Chart.js để vẽ dữ liệu SHAP trả về từ API).
  - `counselor-dashboard/`: Giao diện dành cho Giáo viên/Cố vấn xem dashboard tổng quan lớp học.
  - `admin/`: Quản lý hệ thống.

---

## 3. Workflow Luồng Xử Lý Chính (Online Prediction Workflow)
Để giúp Agent khác hiểu cách các files hoạt động cùng nhau, đây là luồng khi một Học Sinh bấm nút "Dự đoán" ở Frontend:
1. **Frontend (`frontend/src/features/survey/SurveyWizard.tsx`)** thu thập JSON chứa câu trả lời của Học sinh và gọi API `POST /api/v1/predictions` tới **Django Backend (8000)**.
2. **Django Route (`backend_django/apps/predictions/views.py`)** tiếp nhận request. Nó dùng JWT để xác định UserID, sau đó truyền vào Service.
3. **Django Service (`backend_django/apps/predictions/services.py`)** format dữ liệu từ format Khảo sát sang format Feature AI (VD: điểm Toán học, kỹ năng giao tiếp).
4. **Model Client (`backend_django/apps/predictions/model_client.py`)** gửi một POST request qua Internet/LAN tới cổng `8001/predict` của **Model Service**.
5. **Model Service (`model_service/api/routes.py` -> `inference_service.py`)** nhận request, map qua thư viện `ai/career_ai/inference.py`, gọi model XGBoost dự đoán và tính SHAP values, trả về JSON cho Django.
6. **Django Service** nhận JSON kết quả AI, lưu xuống bảng `PredictionResult` trong PostgreSQL bằng ORM, sau đó gọi `recommendations/services.py` để lấy thêm gợi ý Trường ĐH, và trả về cho Frontend.
7. **Frontend (`PredictionResultView.tsx`)** đọc dữ liệu XAI JSON và vẽ biểu đồ giải thích trực quan cho học sinh.

---

## 4. Nguyên Tắc Cốt Lõi Khi Phát Triển & Sửa Lỗi (Dành Cho AI Agents)
- **Tách biệt Model & Backend API:** Khi có lỗi về Load Model hoặc kết quả học máy, **CHỈ sửa trong thư mục `model_service/` hoặc `ai/`**. Khi có lỗi về User, Database, Khảo sát, **CHỈ sửa trong `backend_django/`**. Django tuyệt đối không được `import xgboost` hay `import shap`.
- **Đồng bộ Schema:** Pydantic Model bên FastAPI (`model_service/schemas.py`), Serializers bên Django (`backend_django/apps/predictions/serializers.py`), và TypeScript Interfaces (`frontend/src/types/prediction.ts`) phải luôn khớp nhau 100%. Nếu thêm 1 feature vào AI, phải sửa cả 3 file này.
- **Database Migrations:** Bất kỳ thay đổi nào trong `models.py` của Django đều bắt buộc phải chạy `python manage.py makemigrations` và `migrate`.
- **Cấu hình môi trường:** Các Module liên kết bằng địa chỉ mạng (URL) qua `.env` (Ví dụ `MODEL_SERVICE_URL`). Nếu Agent gặp lỗi "Connection Refused", hãy check lại cấu hình port trong các biến môi trường này ở `settings.py`.
