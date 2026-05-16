# MANUAL TEST CHECKLIST

## Chuẩn bị môi trường

```bash
# Cài đặt dependencies
pip install -r model_service/requirements.txt
pip install -r backend_django/requirements.txt

# Chạy model service (terminal 1)
cd /path/to/repo
python -m uvicorn model_service.main:app --port 8001 --reload

# Chạy Django (terminal 2)
cd backend_django
python manage.py migrate
python manage.py seed_demo
python manage.py runserver 0.0.0.0:8000

# Chạy frontend (terminal 3)
cd frontend
npm install && npm run dev   # http://localhost:5173
```

## Bảng kiểm thử

### 1. Model Service

| # | Bước | Expected | Status |
|---|---|---|---|
| 1.1 | `GET http://127.0.0.1:8001/internal/health` | `{"status": "ok"}` | [ ] |
| 1.2 | `GET http://127.0.0.1:8001/internal/model-info` | model_version=xgb_extended_best_v2, feature_count=45 | [ ] |
| 1.3 | `POST /internal/predict` với 45 features hợp lệ | predicted_label, confidence, explanation có positive/negative | [ ] |
| 1.4 | `POST /internal/predict` với features rỗng `{}` | 500 PREDICTION_FAILED | [ ] |
| 1.5 | Dừng model service → `POST /internal/predict` | 503 MODEL_SERVICE_UNAVAILABLE từ Django | [ ] |

### 2. Django Auth

| # | Bước | Expected | Status |
|---|---|---|---|
| 2.1 | `POST /api/v1/auth/login` với `student@example.com / student123` | access_token, token_type="bearer", user.role="student" | [ ] |
| 2.2 | `POST /api/v1/auth/login` với sai password | 400/401, error.code set | [ ] |
| 2.3 | `GET /api/v1/auth/me` với token hợp lệ | User object với 4 fields | [ ] |
| 2.4 | `GET /api/v1/auth/me` không có token | 401 NOT_AUTHENTICATED | [ ] |
| 2.5 | Login với `counselor@example.com / counselor123` | role="counselor" | [ ] |
| 2.6 | Login với `admin@example.com / admin123` | role="admin" | [ ] |

### 3. Survey Template

| # | Bước | Expected | Status |
|---|---|---|---|
| 3.1 | `GET /api/v1/survey-templates/active` (student token) | template_id="career_survey_v1", 4 sections, feature_set_version="notebook_top_45_v1" | [ ] |
| 3.2 | Các section phải có đủ fields (tổng 45 fields) | Không thiếu field | [ ] |
| 3.3 | Các Vietnamese diacritics phải hiển thị đúng (ĩ, ề, ổ, ư, ...) | Không mojibake | [ ] |

### 4. Prediction Flow (end-to-end)

| # | Bước | Expected | Status |
|---|---|---|---|
| 4.1 | Login → GET survey template → collect 45 answers | Template load OK | [ ] |
| 4.2 | `POST /api/v1/predictions` với feature_set_version và 45 features | PredictionResult với tất cả fields | [ ] |
| 4.3 | prediction_id trả về là UUID hợp lệ | Không null | [ ] |
| 4.4 | explanation.positive có tối đa 5 items, explanation.negative tương tự | Shape đúng | [ ] |
| 4.5 | `GET /api/v1/predictions/{id}` với student token | Same PredictionResult | [ ] |
| 4.6 | Student không được GET prediction của student khác | 403 FORBIDDEN | [ ] |
| 4.7 | confidence < 0.55 → warning_flags chứa "low_confidence" | Kiểm tra với features yếu | [ ] |

### 5. Recommendation

| # | Bước | Expected | Status |
|---|---|---|---|
| 5.1 | `POST /api/v1/recommendations` với prediction_id hợp lệ | recommendation string không rỗng, mention predicted_label_vi | [ ] |
| 5.2 | Prediction có warning_flags → recommendation có cảnh báo "chưa thật rõ" | Text khớp | [ ] |
| 5.3 | recommendation_id == prediction_id | Khớp | [ ] |

### 6. Student & Dashboard

| # | Bước | Expected | Status |
|---|---|---|---|
| 6.1 | `GET /api/v1/students` với student token | 403 FORBIDDEN | [ ] |
| 6.2 | `GET /api/v1/students` với counselor token | Danh sách học sinh | [ ] |
| 6.3 | `GET /api/v1/admin/model-versions` với admin token | Danh sách model versions | [ ] |
| 6.4 | `GET /api/v1/admin/statistics` với counselor token | total_students, label_distribution, confidence_buckets | [ ] |
| 6.5 | `GET /api/v1/admin/statistics` với student token | 403 FORBIDDEN | [ ] |

### 7. Frontend UI

| # | Bước | Expected | Status |
|---|---|---|---|
| 7.1 | Mở `http://localhost:5173` | Trang login hiển thị | [ ] |
| 7.2 | Login với student@example.com / student123 | Redirect vào survey wizard | [ ] |
| 7.3 | Survey wizard load đúng số section và câu hỏi | 4 sections, Vietnamese labels | [ ] |
| 7.4 | Điền hết câu hỏi → Submit | Hiển thị PredictionResultView | [ ] |
| 7.5 | PredictionResultView có chart probabilities, explanation factors | Không lỗi render | [ ] |
| 7.6 | Click "Gợi ý ngành" → Recommendation text hiện | Text đầy đủ | [ ] |
| 7.7 | Login với counselor → CounselorDashboard | Danh sách học sinh load | [ ] |
| 7.8 | Click vào học sinh → prediction history của học sinh đó | Predictions list đúng | [ ] |
| 7.9 | Login với admin → AdminDashboard | Statistics charts load | [ ] |
| 7.10 | Logout → clear localStorage access_token | Token bị xóa | [ ] |

### 8. Error handling & Edge cases

| # | Bước | Expected | Status |
|---|---|---|---|
| 8.1 | Dừng model service trong lúc submit survey | UI hiển thị error message, không crash | [ ] |
| 8.2 | Gửi thiếu features | Error "FEATURE_SCHEMA_MISMATCH" với danh sách features thiếu | [ ] |
| 8.3 | Token hết hạn | 401, frontend redirect về login | [ ] |
| 8.4 | `GET /api/v1/predictions/invalid-uuid` | 404 NOT_FOUND | [ ] |
| 8.5 | Server Django down | Frontend hiển thị lỗi kết nối | [ ] |

## Các lệnh hữu ích để debug

```bash
# Smoke test model service với sample data
python -m ai.career_ai.inference \
  --artifact-dir ai/artifacts/xgb_extended_best_v2 \
  --sample-dataset <path-to-csv> --row 0

# Kiểm tra Django migrations
cd backend_django && python manage.py showmigrations

# Xem demo data đã seed
cd backend_django && python manage.py shell -c "
from apps.students.models import Student
from apps.predictions.models import PredictionResult
print(f'Students: {Student.objects.count()}')
print(f'Predictions: {PredictionResult.objects.count()}')
"

# Re-seed (nếu DB bị reset)
cd backend_django && python manage.py migrate && python manage.py seed_demo
```

## Checklist hoàn thành migration

- [ ] Model service chạy và `/internal/health` trả OK
- [ ] Django chạy và `/api/v1/auth/login` trả đúng shape
- [ ] Frontend gọi Django (không gọi FastAPI cũ)
- [ ] Luồng survey → predict → recommendation hoạt động end-to-end
- [ ] CounselorDashboard và AdminDashboard load dữ liệu
- [ ] Error khi model service down được xử lý gracefully
- [ ] Demo data seed xong (3 users, 12 students, 12 predictions)
- [ ] `backend/` cũ còn đó (chưa xóa)
- [ ] Docs: MIGRATION_ANALYSIS, API_CONTRACT, MANUAL_TEST_CHECKLIST có
