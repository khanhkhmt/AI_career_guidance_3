# 05. Thiết Kế Database PostgreSQL

Database dùng PostgreSQL theo chiến lược Hybrid Relational-JSON: dữ liệu lõi được chuẩn hóa bằng bảng quan hệ, còn dữ liệu phân tích linh hoạt của AI/XAI được lưu bằng JSONB.

## 1. Nguyên tắc thiết kế

- Dữ liệu định danh và quan hệ phải dùng khóa chính/khóa ngoại.
- Survey answers, probabilities, SHAP values và model config dùng JSONB để linh hoạt.
- Mỗi prediction phải truy vết được:
  - user tạo request.
  - học sinh.
  - survey response.
  - model version.
  - feature set version.
  - input snapshot.
  - output prediction.
  - explanation.
- Không ghi đè model version cũ; chỉ đánh dấu active/inactive.

## 2. Nhóm bảng

| Nhóm | Bảng |
| --- | --- |
| Quản trị | `users`, `roles`, `user_roles`, `audit_logs` |
| Học sinh | `students`, `counselor_student_assignments` |
| Danh mục | `career_groups`, `survey_templates`, `survey_questions` |
| Khảo sát | `survey_responses` |
| AI/model | `data_versions`, `feature_sets`, `model_versions`, `training_runs` |
| Dự đoán/XAI | `prediction_requests`, `prediction_results`, `xai_explanations`, `inference_logs` |

## 3. Bảng lõi

### `users`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `email` | TEXT UNIQUE | |
| `password_hash` | TEXT | |
| `full_name` | TEXT | |
| `is_active` | BOOLEAN | |
| `created_at` | TIMESTAMPTZ | |
| `updated_at` | TIMESTAMPTZ | |

### `roles`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `code` | TEXT UNIQUE | `student`, `counselor`, `admin` |
| `name` | TEXT | |

### `students`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `user_id` | UUID FK nullable | Nếu học sinh có tài khoản riêng. |
| `student_code` | TEXT UNIQUE nullable | Mã học sinh nội bộ. |
| `full_name` | TEXT | |
| `school_name` | TEXT nullable | |
| `class_name` | TEXT nullable | |
| `profile_data` | JSONB | Thông tin nền linh hoạt. |
| `created_at` | TIMESTAMPTZ | |

### `career_groups`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `code` | TEXT UNIQUE | `social`, `management`, ... |
| `name_vi` | TEXT | Tên tiếng Việt. |
| `description` | TEXT | |
| `is_supported_by_active_model` | BOOLEAN | Baseline 4 lớp sẽ false cho Nghệ thuật/Nghiên cứu. |

## 4. Survey schema và response

### `survey_templates`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `code` | TEXT UNIQUE | `career_survey_v1` |
| `feature_set_version` | TEXT | `fs_xgb_54_v1` |
| `schema` | JSONB | Section/field/options để frontend render. |
| `is_active` | BOOLEAN | |
| `created_at` | TIMESTAMPTZ | |

### `survey_responses`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `student_id` | UUID FK | |
| `template_id` | UUID FK | |
| `answers` | JSONB | Raw answers theo feature code. |
| `normalized_features` | JSONB | Feature đã chuẩn hóa trước prediction. |
| `submitted_by` | UUID FK users | |
| `submitted_at` | TIMESTAMPTZ | |

Index:

```sql
CREATE INDEX idx_survey_responses_student_id ON survey_responses(student_id);
CREATE INDEX idx_survey_responses_answers_gin ON survey_responses USING GIN (answers);
```

## 5. Model versioning

### `data_versions`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `code` | TEXT UNIQUE | `data_nckh_ver2_2026_04_26` |
| `source_path` | TEXT | |
| `row_count` | INTEGER | |
| `column_count` | INTEGER | |
| `label_distribution` | JSONB | |
| `created_at` | TIMESTAMPTZ | |

### `feature_sets`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `version` | TEXT UNIQUE | `fs_xgb_54_v1` |
| `features` | JSONB | Danh sách feature theo thứ tự. |
| `dropped_columns` | JSONB | Các cột drop và lý do. |
| `created_at` | TIMESTAMPTZ | |

### `model_versions`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `version` | TEXT UNIQUE | `xgb_baseline_4class_v1` |
| `feature_set_version` | TEXT | |
| `data_version` | TEXT | |
| `artifact_uri` | TEXT | Đường dẫn `pipeline.joblib`. |
| `label_mapping` | JSONB | |
| `metrics` | JSONB | Accuracy, macro F1, weighted F1, per-class report. |
| `config` | JSONB | Hyperparameters, split, seed. |
| `global_explanation` | JSONB | SHAP global. |
| `is_active` | BOOLEAN | Chỉ một model active cho mỗi task. |
| `created_at` | TIMESTAMPTZ | |

## 6. Prediction và XAI

### `prediction_requests`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `student_id` | UUID FK | |
| `survey_response_id` | UUID FK nullable | |
| `requested_by` | UUID FK users | |
| `request_payload` | JSONB | Payload gốc. |
| `created_at` | TIMESTAMPTZ | |

### `prediction_results`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `request_id` | UUID FK | |
| `student_id` | UUID FK | |
| `model_version_id` | UUID FK | |
| `predicted_label` | TEXT | Internal code. |
| `predicted_label_vi` | TEXT | |
| `confidence` | NUMERIC(5,4) | |
| `probabilities` | JSONB | Map/list xác suất từng nhóm. |
| `warning_flags` | JSONB | |
| `input_snapshot` | JSONB | Feature đúng lúc inference. |
| `created_at` | TIMESTAMPTZ | |

Index:

```sql
CREATE INDEX idx_prediction_results_student_id ON prediction_results(student_id);
CREATE INDEX idx_prediction_results_model_version ON prediction_results(model_version_id);
CREATE INDEX idx_prediction_results_probabilities_gin ON prediction_results USING GIN (probabilities);
```

### `xai_explanations`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `prediction_result_id` | UUID FK | |
| `method` | TEXT | `shap` |
| `local_explanation` | JSONB | Positive/negative feature impacts. |
| `raw_values` | JSONB | Tùy chọn lưu SHAP raw. |
| `created_at` | TIMESTAMPTZ | |

### `inference_logs`

| Cột | Kiểu | Ghi chú |
| --- | --- | --- |
| `id` | UUID PK | |
| `prediction_result_id` | UUID FK nullable | |
| `model_version` | TEXT | |
| `status` | TEXT | `success`, `failed` |
| `latency_ms` | INTEGER | |
| `error_code` | TEXT nullable | |
| `error_detail` | JSONB nullable | |
| `created_at` | TIMESTAMPTZ | |

## 7. DDL rút gọn cho MVP

```sql
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

CREATE TABLE users (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  full_name TEXT NOT NULL,
  is_active BOOLEAN NOT NULL DEFAULT TRUE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now(),
  updated_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE students (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  user_id UUID REFERENCES users(id),
  student_code TEXT UNIQUE,
  full_name TEXT NOT NULL,
  school_name TEXT,
  class_name TEXT,
  profile_data JSONB NOT NULL DEFAULT '{}'::jsonb,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE model_versions (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  version TEXT NOT NULL UNIQUE,
  feature_set_version TEXT NOT NULL,
  data_version TEXT NOT NULL,
  artifact_uri TEXT NOT NULL,
  label_mapping JSONB NOT NULL,
  metrics JSONB NOT NULL DEFAULT '{}'::jsonb,
  config JSONB NOT NULL DEFAULT '{}'::jsonb,
  global_explanation JSONB NOT NULL DEFAULT '{}'::jsonb,
  is_active BOOLEAN NOT NULL DEFAULT FALSE,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE survey_responses (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id),
  template_id UUID,
  answers JSONB NOT NULL,
  normalized_features JSONB NOT NULL DEFAULT '{}'::jsonb,
  submitted_by UUID REFERENCES users(id),
  submitted_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE prediction_results (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  student_id UUID NOT NULL REFERENCES students(id),
  survey_response_id UUID REFERENCES survey_responses(id),
  model_version_id UUID NOT NULL REFERENCES model_versions(id),
  predicted_label TEXT NOT NULL,
  predicted_label_vi TEXT NOT NULL,
  confidence NUMERIC(5,4) NOT NULL,
  probabilities JSONB NOT NULL,
  warning_flags JSONB NOT NULL DEFAULT '[]'::jsonb,
  input_snapshot JSONB NOT NULL,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE TABLE xai_explanations (
  id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
  prediction_result_id UUID NOT NULL REFERENCES prediction_results(id) ON DELETE CASCADE,
  method TEXT NOT NULL,
  local_explanation JSONB NOT NULL,
  raw_values JSONB,
  created_at TIMESTAMPTZ NOT NULL DEFAULT now()
);
```

## 8. Backup và dữ liệu nhạy cảm

- Backup PostgreSQL định kỳ.
- Không export dữ liệu học sinh kèm thông tin định danh nếu không cần.
- Với dữ liệu nghiên cứu, tạo bản anonymized.
- Audit mọi thao tác export, activate model và xóa dữ liệu.
