# 03. Hướng Dẫn Code Backend FastAPI

Backend là bộ điều phối trung tâm: xác thực, phân quyền, validate dữ liệu, đọc/ghi PostgreSQL, gọi AI runtime và trả JSON cho frontend.

## 1. Stack đề xuất

- Python 3.12.
- FastAPI.
- Pydantic v2.
- SQLAlchemy 2.x.
- Alembic.
- PostgreSQL.
- JWT access token.
- Passlib/bcrypt cho password hash.
- Pytest cho test.
- HTTPX nếu AI runtime tách service riêng.

## 2. Cấu trúc thư mục

```text
backend/
  app/
    main.py
    core/
      config.py
      security.py
      permissions.py
      logging.py
    db/
      session.py
      base.py
    models/
      user.py
      student.py
      survey.py
      prediction.py
      model_version.py
    schemas/
      auth.py
      student.py
      survey.py
      prediction.py
      model_version.py
    api/
      deps.py
      routes/
        auth.py
        students.py
        surveys.py
        predictions.py
        counselor.py
        admin.py
    repositories/
      student_repository.py
      prediction_repository.py
      model_repository.py
    services/
      prediction_service.py
      survey_service.py
      ai_runtime.py
      recommendation_service.py
    tests/
  alembic/
  pyproject.toml
```

## 3. Role-based access control

Roles MVP:

- `student`
- `counselor`
- `admin`

Quy tắc:

- Student chỉ xem/sửa hồ sơ và prediction của chính mình.
- Counselor xem học sinh được phân quyền theo lớp/trường/assignment.
- Admin quản trị toàn hệ thống.
- Mọi endpoint prediction/history phải kiểm tra quyền truy cập student.

## 4. API endpoints

### Auth

| Method | Path | Mục đích |
| --- | --- | --- |
| `POST` | `/api/v1/auth/login` | Đăng nhập, trả access token. |
| `GET` | `/api/v1/auth/me` | Lấy thông tin user hiện tại. |

### Student

| Method | Path | Mục đích |
| --- | --- | --- |
| `POST` | `/api/v1/students` | Tạo hồ sơ học sinh. |
| `GET` | `/api/v1/students/{student_id}` | Xem hồ sơ. |
| `PATCH` | `/api/v1/students/{student_id}` | Cập nhật hồ sơ. |
| `GET` | `/api/v1/students/{student_id}/predictions` | Lịch sử dự đoán. |

### Survey

| Method | Path | Mục đích |
| --- | --- | --- |
| `GET` | `/api/v1/survey-templates/active` | Lấy form schema đang dùng. |
| `POST` | `/api/v1/students/{student_id}/survey-responses` | Lưu câu trả lời khảo sát. |
| `GET` | `/api/v1/survey-responses/{response_id}` | Xem câu trả lời đã lưu. |

### Prediction

| Method | Path | Mục đích |
| --- | --- | --- |
| `POST` | `/api/v1/predictions` | Tạo dự đoán từ student/survey hiện có hoặc input trực tiếp. |
| `GET` | `/api/v1/predictions/{prediction_id}` | Xem chi tiết dự đoán. |
| `POST` | `/api/v1/recommendations` | Tạo gợi ý học tập sau dự đoán, tùy chọn LLM. |

### Admin

| Method | Path | Mục đích |
| --- | --- | --- |
| `GET` | `/api/v1/admin/model-versions` | Danh sách model version. |
| `PATCH` | `/api/v1/admin/model-versions/{id}/activate` | Kích hoạt model. |
| `GET` | `/api/v1/admin/training-runs` | Lịch sử train. |
| `GET` | `/api/v1/admin/inference-logs` | Log suy luận. |

## 5. Request/response `/predictions`

### Request theo survey đã lưu

```json
{
  "student_id": "f3024e6a-5f1e-4f31-920e-3c43a21b5d12",
  "survey_response_id": "0f9a4c0a-1c18-4b8c-9dd2-9a9d2b5ef4d2",
  "model_version": "active"
}
```

### Request input trực tiếp

```json
{
  "student_id": "f3024e6a-5f1e-4f31-920e-3c43a21b5d12",
  "feature_set_version": "fs_xgb_54_v1",
  "features": {
    "Q5P1_cat_gender": "Nữ",
    "Q6P2O1_cat_engineering_technology_interest": 5
  }
}
```

### Response

```json
{
  "prediction_id": "uuid",
  "student_id": "uuid",
  "model_version": "xgb_baseline_4class_v1",
  "feature_set_version": "fs_xgb_54_v1",
  "predicted_label": "social",
  "predicted_label_vi": "Xã hội",
  "confidence": 0.78,
  "probabilities": [
    {"label": "social", "label_vi": "Xã hội", "probability": 0.78},
    {"label": "engineering_technology", "label_vi": "Kĩ thuật, công nghệ", "probability": 0.11}
  ],
  "warning_flags": [],
  "explanation": {
    "positive": [],
    "negative": []
  },
  "created_at": "2026-04-26T01:20:00+07:00"
}
```

## 6. Prediction service

Route không gọi model trực tiếp. Route gọi service:

```python
class PredictionService:
    def create_prediction(self, request: PredictionCreate, actor: User) -> PredictionRead:
        self.permission_service.ensure_can_predict(actor, request.student_id)
        student = self.student_repo.get_or_404(request.student_id)
        features = self.survey_service.build_features(request)
        active_model = self.model_repo.get_active_model()
        ai_result = self.ai_runtime.predict(
            features=features,
            model_version=active_model.version,
            feature_set_version=active_model.feature_set_version,
        )
        prediction = self.prediction_repo.save(
            student=student,
            input_snapshot=features,
            ai_result=ai_result,
        )
        return PredictionRead.from_orm(prediction)
```

## 7. AI runtime integration

MVP có thể load pipeline trực tiếp trong backend process:

```text
backend -> ai_runtime.py -> joblib.load(pipeline.joblib) -> predict
```

Khi mở rộng, tách AI service:

```text
backend -> HTTP/gRPC -> ai-service -> pipeline -> response
```

Yêu cầu:

- Cache model artifact trong memory.
- Reload khi admin activate model version mới.
- Nếu artifact không tồn tại, trả `503 MODEL_NOT_READY`.
- Log latency và model version cho từng inference.

## 8. Error format

Tất cả lỗi API trả cùng format:

```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Input thiếu feature bắt buộc.",
    "details": {
      "missing_features": ["Q5P1_cat_gender"]
    }
  }
}
```

Code lỗi chính:

- `AUTH_REQUIRED`
- `FORBIDDEN`
- `NOT_FOUND`
- `VALIDATION_ERROR`
- `MODEL_NOT_READY`
- `FEATURE_SCHEMA_MISMATCH`
- `PREDICTION_FAILED`

## 9. Bảo mật và riêng tư

- Password hash bằng bcrypt/argon2.
- JWT ngắn hạn; refresh token nếu cần.
- Không log raw password/token.
- Audit log cho admin action, model activation và export dữ liệu.
- Hạn chế trả raw survey data cho role không cần.
- Không cho student xem dữ liệu của student khác.

## 10. Recommendation service tùy chọn

Endpoint `/recommendations` nhận `prediction_id`, lấy kết quả dự đoán và XAI, sau đó gọi LLM hoặc rule-based template.

Nguyên tắc:

- Không thay đổi nhãn dự đoán.
- Không tạo xác suất mới.
- Không đưa kết luận tuyệt đối.
- Luôn kèm câu nhắc trao đổi với cố vấn khi confidence thấp.

## 11. Test backend bắt buộc

- Auth: login thành công/thất bại.
- RBAC: student không xem prediction của người khác.
- Survey validation: thiếu feature bắt buộc trả lỗi rõ.
- Prediction happy path: lưu prediction và trả response đúng schema.
- Model not ready: trả 503.
- Low confidence: response có `warning_flags`.
- Admin activate model: chỉ admin được kích hoạt.
