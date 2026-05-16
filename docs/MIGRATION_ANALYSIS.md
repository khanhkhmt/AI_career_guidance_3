# MIGRATION ANALYSIS — FastAPI → Django REST Framework

## 1. Kiến trúc cũ

```
React Frontend (Vite + TS, port 5173)
        ↓ Bearer JWT (localStorage)
FastAPI (port 8000, /api/v1)
        ├─ routes/  (auth, predictions, students, surveys, admin)
        ├─ services/ (prediction_service, ai_runtime, survey_catalog, recommendation_service)
        ├─ models/entities.py (SQLAlchemy 2.0)
        └─ core/ (custom JWT HS256, AppError, config dataclass)
                        ↓ Python import
              ai/career_ai/inference.py
                        ↓ joblib.load
              ai/artifacts/<version>/pipeline.joblib
```

**Auth cũ:** JWT HS256 tự cài, payload `{sub, role, exp}`, 8h expiry.  
**DB cũ:** SQLAlchemy + SQLite (dev) / PostgreSQL (prod). Schema tạo bằng `create_all`.  
**Error envelope:** `{"error": {"code", "message", "details"}}`.

## 2. Kiến trúc mới

```
React Frontend (không đổi, port 5173)
        ↓ Bearer JWT (localStorage, same shape)
Django REST Framework (port 8000, /api/v1)
        ├─ apps/accounts  (auth, JWT via SimpleJWT)
        ├─ apps/students
        ├─ apps/surveys   (SurveyCatalogService đọc JSON, KHÔNG dùng joblib)
        ├─ apps/predictions (model_client.py → HTTP → model service)
        ├─ apps/dashboard  (admin statistics)
        └─ common/exceptions (AppError envelope giống cũ)
                        ↓ httpx POST
FastAPI Model Service (port 8001, /internal/*)
        ├─ InferenceService (wrap load_artifact + predict_one)
        └─ ExplanationService (port _build_explanation)
                        ↓ Python import (KHÔNG THAY ĐỔI)
              ai/career_ai/inference.py
```

## 3. Thống kê endpoint

| Endpoint | Method | Auth | App Django |
|---|---|---|---|
| /api/v1/auth/login | POST | — | accounts |
| /api/v1/auth/me | GET | Bearer | accounts |
| /api/v1/survey-templates/active | GET | Bearer | surveys |
| /api/v1/predictions | POST | Bearer | predictions |
| /api/v1/predictions/{id} | GET | Bearer | predictions |
| /api/v1/recommendations | POST | Bearer | predictions |
| /api/v1/students | GET | Bearer (staff) | students |
| /api/v1/students/{id} | GET | Bearer (owner/staff) | students |
| /api/v1/students/{id}/predictions | GET | Bearer (owner/staff) | students |
| /api/v1/admin/model-versions | GET | Bearer (staff) | dashboard |
| /api/v1/admin/statistics | GET | Bearer (staff) | dashboard |

Model service (internal, không expose ra ngoài):

| Endpoint | Method |
|---|---|
| /internal/health | GET |
| /internal/model-info | GET |
| /internal/predict | POST |

## 4. Database entities mapping

| SQLAlchemy (cũ) | Django Model (mới) | db_table |
|---|---|---|
| `User` | `accounts.User` | `users` |
| `Student` | `students.Student` | `students` |
| `SurveyResponse` | `surveys.SurveyResponse` | `survey_responses` |
| `ModelVersion` | `predictions.ModelVersion` | `model_versions` |
| `PredictionResult` | `predictions.PredictionResult` | `prediction_results` |
| `XAIExplanation` | `predictions.XAIExplanation` | `xai_explanations` |

Tất cả field name giữ nguyên. Django dùng `JSONField` cho các cột JSON (tương đương với JSON của SQLAlchemy).

## 5. AI Feature mapping

| Thành phần | Cũ | Mới |
|---|---|---|
| Đọc artifact | `load_artifact()` trong ai_runtime.py | `InferenceService` trong model_service |
| Predict | `predict_one(bundle, features)` | Giữ nguyên — gọi qua `InferenceService.predict()` |
| Explanation | `_build_explanation()` trong ai_runtime.py | `ExplanationService` trong model_service |
| Survey catalog | `SurveyCatalogService` (dùng joblib) | `SurveyCatalogService` Django (đọc JSON trực tiếp) |
| Validate features | `normalize_answers()` | Port 1-1, cùng logic |

**Điểm quan trọng:** Django không import xgboost, sklearn, joblib. Mọi model inference qua HTTP sang model_service.

## 6. Rủi ro đã xác định

| ID | Mô tả | Mức | Trạng thái |
|---|---|---|---|
| R1 | Feature name/order sai khi gọi model service | Cao | Mitigated: model service validate qua feature_schema |
| R2 | Auth response shape frontend phải khớp | Cao | Mitigated: CustomTokenObtainPairSerializer trả exact shape |
| R3 | Error envelope không khớp | Cao | Mitigated: app_exception_handler chuẩn hoá |
| R4 | Demo data seed | Trung | Mitigated: management command seed_demo |
| R5 | _build_explanation logic | Trung | Mitigated: port byte-for-byte sang ExplanationService |
| R6 | Model service down | Trung | Mitigated: httpx timeout + AppError(503) |
| R7 | CORS regex Docker hostname | Thấp | Mitigated: CORS_ALLOWED_ORIGIN_REGEXES |
| R8 | Frontend không gửi student_id | Trung | Mitigated: _get_or_create_student() |
| R9 | Hai artifact khác feature set | Thấp | Mitigated: active artifact controls template |

## 7. Những phần còn cần xác nhận

- [ ] **PostgreSQL production:** Nếu muốn dùng PostgreSQL, cần đặt `DATABASE_URL` và cài `psycopg2-binary`. Hiện tại default là SQLite.
- [ ] **Docker Compose:** File `docker-compose.yml` hiện tại chạy `Dockerfile.backend` (FastAPI cũ). Cần cập nhật để chạy Django và model service khi bạn sẵn sàng.
- [ ] **dj-database-url:** `settings.py` có import `dj_database_url` khi `DATABASE_URL` được set — cần cài package này (`pip install dj-database-url`) khi dùng Postgres.
- [ ] **Migrations:** Cần chạy `python manage.py makemigrations && python manage.py migrate` lần đầu.
- [ ] **`backend/` cũ:** Được giữ lại, chưa xóa. Xóa sau khi Django chạy ổn.

## 8. Files đã tạo mới

```
model_service/
  __init__.py
  main.py
  config.py
  schemas.py
  requirements.txt
  api/__init__.py
  api/routes.py
  services/__init__.py
  services/inference_service.py
  services/explanation_service.py

backend_django/
  manage.py
  requirements.txt
  config/__init__.py
  config/settings.py
  config/urls.py
  config/wsgi.py
  config/asgi.py
  common/__init__.py
  common/exceptions.py
  apps/__init__.py
  apps/accounts/{__init__, models, serializers, views, urls, apps, admin, permissions}.py
  apps/students/{__init__, models, serializers, views, urls, apps, admin}.py
  apps/surveys/{__init__, models, services, views, urls, apps, admin}.py
  apps/predictions/{__init__, models, model_client, services, serializers, views, urls, apps, admin}.py
  apps/predictions/management/commands/seed_demo.py
  apps/recommendations/{__init__, services, apps}.py
  apps/dashboard/{__init__, views, urls, apps}.py

docs/
  MIGRATION_ANALYSIS.md  (this file)
  API_CONTRACT_AND_FEATURE_MAPPING.md
  MANUAL_TEST_CHECKLIST.md

.env.example  (updated)
frontend/.env.example (new)
```
