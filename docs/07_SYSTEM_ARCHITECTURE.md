# 07. Kiến Trúc Hệ Thống

Tài liệu này mô tả kiến trúc triển khai cho hệ thống dự đoán nhóm ngành nghề có khả năng giải thích. Thiết kế ưu tiên tính tái lập của AI pipeline, khả năng truy vết dữ liệu, phân quyền trong môi trường giáo dục và khả năng mở rộng dần từ MVP self-host.

## 1. Tóm tắt kiến trúc

Hệ thống dùng kiến trúc 5 lớp:

| Lớp | Thành phần | Trách nhiệm |
| --- | --- | --- |
| User Layer | Web frontend | Nhập khảo sát, xem dự đoán, dashboard cố vấn, quản trị. |
| Business Layer | FastAPI application services | Xác thực, phân quyền, nghiệp vụ, điều phối prediction, lưu kết quả. |
| AI Model Layer | Career AI runtime/package | Preprocess, XGBoost inference, probability, SHAP/XAI. |
| Database Layer | PostgreSQL + JSONB | Lưu user, student, survey, model version, prediction, explanation. |
| Infrastructure Layer | Docker Compose/self-host | Chạy frontend, backend, database, model artifact, logging, backup. |

MVP nên triển khai theo hướng **modular monolith**: frontend, backend và AI package tách thư mục rõ ràng, nhưng backend có thể load AI artifact trực tiếp. Khi số lượng người dùng tăng, AI runtime có thể tách thành service riêng mà không đổi contract API.

## 2. Sơ đồ C4 Context

```mermaid
flowchart LR
    Student[Học sinh]
    Counselor[Giáo viên / Cố vấn]
    Admin[Quản trị viên]

    System[Hệ thống dự đoán nghề nghiệp có giải thích]

    DB[(PostgreSQL)]
    Model[(Model Artifact Store)]
    LLM[LLM Recommendation Service tùy chọn]

    Student -->|Điền khảo sát, xem kết quả| System
    Counselor -->|Theo dõi, tư vấn, xem XAI| System
    Admin -->|Quản trị user, model, danh mục| System

    System -->|Đọc/ghi dữ liệu| DB
    System -->|Load pipeline.joblib, manifest| Model
    System -.->|Sinh khuyến nghị mềm| LLM
```

## 3. Sơ đồ Container

```mermaid
flowchart TB
    subgraph Browser[User Layer]
        Web[React/TypeScript Web App]
    end

    subgraph Backend[Business Layer - FastAPI]
        API[API Routes]
        Auth[Auth & RBAC]
        SurveyService[Survey Service]
        PredictionService[Prediction Service]
        RecommendationService[Recommendation Service]
        AdminService[Admin Service]
        AIRuntimeAdapter[AI Runtime Adapter]
    end

    subgraph AI[AI Model Layer]
        Schema[Feature Schema Validator]
        Pipeline[Preprocessing Pipeline]
        XGB[Hybrid XGBoost Model]
        XAI[SHAP/XAI Explainer]
        Registry[Model Registry Reader]
    end

    subgraph Data[Database Layer]
        Postgres[(PostgreSQL)]
        ArtifactStore[(Local/S3-like Artifact Store)]
    end

    Web -->|HTTPS JSON API| API
    API --> Auth
    API --> SurveyService
    API --> PredictionService
    API --> AdminService
    PredictionService --> AIRuntimeAdapter
    AIRuntimeAdapter --> Schema
    Schema --> Pipeline
    Pipeline --> XGB
    XGB --> XAI
    Registry --> ArtifactStore
    API --> Postgres
    PredictionService --> Postgres
    SurveyService --> Postgres
    AdminService --> Postgres
```

## 4. Kiến trúc runtime MVP

MVP dùng 4 process chính:

| Process | Công nghệ | Port đề xuất | Ghi chú |
| --- | --- | ---: | --- |
| Frontend | React + Vite/Next.js | 3000 hoặc 5173 | Gọi API backend. |
| Backend | FastAPI + Uvicorn | 8000 | Load AI package hoặc gọi AI service. |
| Database | PostgreSQL | 5432 | Lưu dữ liệu lõi và JSONB phân tích. |
| Admin DB Tool tùy chọn | pgAdmin/Adminer | 5050 | Chỉ bật local/dev. |

MVP artifact layout:

```text
ai/artifacts/
  xgb_baseline_4class_v1/
    pipeline.joblib
    manifest.json
    metrics.json
    label_mapping.json
    feature_schema.json
    global_explanation.json
```

Backend đọc model active từ bảng `model_versions`, sau đó load `artifact_uri`.

## 5. Kiến trúc thư mục dự án

```text
AI_career_guidance/
  README.md
  docs/
    00_SOURCE_ANALYSIS.md
    01_PROJECT_SPEC.md
    02_AI_MODEL_GUIDE.md
    03_BACKEND_GUIDE.md
    04_FRONTEND_GUIDE.md
    05_DATABASE_DESIGN.md
    06_IMPLEMENTATION_ROADMAP.md
    07_SYSTEM_ARCHITECTURE.md

  ai/
    career_ai/
      data_schema.py
      feature_sets.py
      preprocessing.py
      train.py
      evaluate.py
      inference.py
      explain.py
      registry.py
    configs/
    artifacts/
    tests/

  backend/
    app/
      main.py
      api/
        routes/
      core/
      db/
      models/
      schemas/
      repositories/
      services/
        ai_runtime.py
        prediction_service.py
        survey_service.py
    alembic/
    tests/

  frontend/
    src/
      api/
      components/
      features/
        auth/
        survey/
        prediction-result/
        counselor-dashboard/
        admin/
      routes/
      types/

  infra/
    docker-compose.yml
    postgres/
```

## 6. Luồng dự đoán online

```mermaid
sequenceDiagram
    actor User as Học sinh/Cố vấn
    participant Web as Frontend
    participant API as FastAPI Backend
    participant Auth as Auth/RBAC
    participant DB as PostgreSQL
    participant AI as AI Runtime
    participant XAI as XAI Module

    User->>Web: Nhập hồ sơ/khảo sát hoặc bấm dự đoán
    Web->>API: POST /api/v1/predictions
    API->>Auth: Xác thực token và quyền truy cập
    Auth-->>API: Cho phép hoặc từ chối
    API->>DB: Lấy student, survey response, active model
    DB-->>API: Dữ liệu hồ sơ + model_version
    API->>AI: predict(features, model_version)
    AI->>AI: Validate schema, normalize, preprocess
    AI->>AI: XGBoost predict_proba
    AI->>XAI: Tạo local explanation
    XAI-->>AI: Top feature impact
    AI-->>API: Prediction payload
    API->>DB: Lưu prediction, probability, explanation, log
    API-->>Web: JSON result
    Web-->>User: Hiển thị nhãn, xác suất, XAI, warning
```

## 7. Luồng training/retraining

Training không chạy trong request người dùng. Training là batch job do admin hoặc lịch định kỳ kích hoạt.

```mermaid
flowchart TD
    Raw[Raw CSV / Exported Survey Data]
    Validate[Validate Dataset Schema]
    Clean[Clean + Unicode Normalize]
    Split[Stratified Train/Test Split]
    Train[Train Pipeline: Preprocess + XGBoost]
    Eval[Evaluate: Accuracy, Macro F1, Weighted F1, Confusion Matrix]
    Explain[Generate Global SHAP]
    Package[Package Artifact]
    Register[Register model_versions]
    Activate{Admin activate?}
    Serve[Serve Active Model]

    Raw --> Validate
    Validate --> Clean
    Clean --> Split
    Split --> Train
    Train --> Eval
    Eval --> Explain
    Explain --> Package
    Package --> Register
    Register --> Activate
    Activate -->|Có| Serve
    Activate -->|Không| Register
```

Artifact phải được version hóa theo:

- `dataset_version`
- `feature_set_version`
- `model_version`
- `label_policy`
- `training_config`
- `metrics`

## 8. Backend module architecture

```mermaid
flowchart LR
    Routes[API Routes]
    Schemas[Pydantic Schemas]
    Services[Application Services]
    Repos[Repositories]
    Models[SQLAlchemy Models]
    DB[(PostgreSQL)]
    AIAdapter[AI Runtime Adapter]

    Routes --> Schemas
    Routes --> Services
    Services --> Repos
    Repos --> Models
    Models --> DB
    Services --> AIAdapter
```

Quy tắc:

- Route chỉ nhận request, gọi service và trả response.
- Service chứa nghiệp vụ: permission, tạo prediction, lưu log.
- Repository chứa query database.
- AI adapter là ranh giới duy nhất giữa backend và model.
- Không để route tự xử lý preprocessing hoặc gọi `joblib` trực tiếp.

## 9. AI module architecture

```mermaid
flowchart TB
    Input[Raw Feature JSON]
    Validator[Schema Validator]
    Normalizer[Text/Value Normalizer]
    FeatureOrder[Feature Order Resolver]
    Preprocess[Saved Preprocessing Pipeline]
    Model[XGBoost Classifier]
    Probability[Probability + Confidence Policy]
    Explainer[SHAP Explainer]
    Output[Prediction Contract JSON]

    Input --> Validator
    Validator --> Normalizer
    Normalizer --> FeatureOrder
    FeatureOrder --> Preprocess
    Preprocess --> Model
    Model --> Probability
    Model --> Explainer
    Probability --> Output
    Explainer --> Output
```

Quy tắc:

- Feature order lấy từ `feature_schema.json`, không lấy theo thứ tự JSON request.
- Unknown category không được làm crash inference.
- Pipeline train và pipeline inference phải là cùng một artifact.
- XAI dùng cùng vector đầu vào đã qua pipeline để tránh giải thích lệch.

## 10. Frontend architecture

```mermaid
flowchart TB
    Routes[Routes]
    FeatureModules[Feature Modules]
    SharedUI[Shared UI Components]
    APIClient[API Client]
    Query[Server State: TanStack Query]
    Forms[Form State: React Hook Form]

    Routes --> FeatureModules
    FeatureModules --> SharedUI
    FeatureModules --> APIClient
    FeatureModules --> Query
    FeatureModules --> Forms
    APIClient --> Backend[FastAPI]
```

Module frontend:

| Module | Màn hình |
| --- | --- |
| `auth` | Login, current user. |
| `student-profile` | Hồ sơ học sinh. |
| `survey` | Survey wizard schema-driven. |
| `prediction-result` | Kết quả, xác suất, XAI, recommendation. |
| `counselor-dashboard` | Danh sách học sinh, filter confidence thấp. |
| `admin` | User, model version, survey template. |

## 11. Database architecture

```mermaid
erDiagram
    USERS ||--o{ STUDENTS : owns
    STUDENTS ||--o{ SURVEY_RESPONSES : submits
    STUDENTS ||--o{ PREDICTION_RESULTS : has
    SURVEY_RESPONSES ||--o{ PREDICTION_RESULTS : used_for
    MODEL_VERSIONS ||--o{ PREDICTION_RESULTS : generated_by
    PREDICTION_RESULTS ||--|| XAI_EXPLANATIONS : explains
    MODEL_VERSIONS ||--o{ TRAINING_RUNS : produced_by

    USERS {
      uuid id
      text email
      text full_name
    }
    STUDENTS {
      uuid id
      uuid user_id
      text student_code
      jsonb profile_data
    }
    SURVEY_RESPONSES {
      uuid id
      uuid student_id
      jsonb answers
      jsonb normalized_features
    }
    MODEL_VERSIONS {
      uuid id
      text version
      text artifact_uri
      jsonb metrics
      jsonb label_mapping
    }
    PREDICTION_RESULTS {
      uuid id
      uuid student_id
      text predicted_label
      numeric confidence
      jsonb probabilities
      jsonb input_snapshot
    }
    XAI_EXPLANATIONS {
      uuid id
      uuid prediction_result_id
      text method
      jsonb local_explanation
    }
```

## 12. Deployment architecture

### MVP local/self-host

```mermaid
flowchart TB
    subgraph Host[Self-host Server / Local Lab Machine]
        Nginx[Nginx optional]
        Frontend[Frontend Container]
        Backend[Backend Container]
        Postgres[(PostgreSQL Container)]
        Volume[(Persistent Volumes)]
        Artifacts[(Model Artifacts Volume)]
    end

    User[Browser] --> Nginx
    Nginx --> Frontend
    Nginx --> Backend
    Frontend --> Backend
    Backend --> Postgres
    Backend --> Artifacts
    Postgres --> Volume
```

### Mở rộng sau MVP

Khi cần scale:

- Tách `ai-service` khỏi backend.
- Dùng queue cho training job.
- Dùng object storage cho model artifact.
- Dùng Redis cache cho session/rate limit nếu cần.
- Dùng monitoring cho latency, error rate, data drift.

```mermaid
flowchart LR
    Web[Frontend]
    API[Backend API]
    AIService[AI Inference Service]
    Worker[Training Worker]
    Queue[Job Queue]
    DB[(PostgreSQL)]
    ObjectStore[(Artifact/Object Storage)]
    Monitor[Monitoring]

    Web --> API
    API --> AIService
    API --> DB
    AIService --> ObjectStore
    API --> Queue
    Queue --> Worker
    Worker --> DB
    Worker --> ObjectStore
    API --> Monitor
    AIService --> Monitor
```

## 13. Security architecture

| Vùng | Kiểm soát |
| --- | --- |
| Frontend | Không lưu dữ liệu nhạy cảm lâu dài trong local storage; token hết hạn. |
| API | JWT, RBAC, request validation, rate limit tùy chọn. |
| Database | FK constraints, audit log, backup, phân quyền kết nối. |
| AI artifact | Chỉ admin/service account được ghi artifact; backend chỉ đọc model active. |
| Logs | Không log password, token, hoặc toàn bộ hồ sơ học sinh nếu không cần. |

RBAC tối thiểu:

```mermaid
flowchart LR
    StudentRole[student] --> OwnProfile[Hồ sơ của mình]
    StudentRole --> OwnPrediction[Kết quả của mình]

    CounselorRole[counselor] --> AssignedStudents[Học sinh được phân quyền]
    CounselorRole --> CounselingNotes[Ghi chú tư vấn]

    AdminRole[admin] --> Users[Quản lý user]
    AdminRole --> Models[Quản lý model version]
    AdminRole --> Catalogs[Danh mục và survey template]
```

## 14. Observability và tracing

Mỗi request prediction cần có:

- `request_id`
- `user_id`
- `student_id`
- `survey_response_id`
- `model_version`
- `feature_set_version`
- `latency_ms`
- `status`
- `warning_flags`

Các chỉ số cần theo dõi:

- API prediction latency p50/p95.
- Tỷ lệ lỗi prediction.
- Tỷ lệ low confidence.
- Phân phối nhãn dự đoán theo thời gian.
- Drift của feature quan trọng.
- Số prediction theo model version.

## 15. Quyết định kiến trúc quan trọng

| Quyết định | Lý do |
| --- | --- |
| Modular monolith cho MVP | Giảm độ phức tạp triển khai nhưng vẫn tách boundary rõ. |
| Full sklearn pipeline artifact | Train và inference không lệch preprocessing. |
| PostgreSQL + JSONB | Giữ dữ liệu lõi nhất quán, vẫn lưu linh hoạt output AI/XAI. |
| Feature set versioning | Notebook dùng 54 feature, mô tả cũ nói 25 feature; cần thử nghiệm nhiều version. |
| Model versioning | Cho phép so sánh, rollback và truy vết prediction cũ. |
| Confidence warning | Dataset mất cân bằng; không nên kết luận mạnh khi xác suất thấp. |
| XAI bắt buộc | Đáp ứng mục tiêu hệ thống có khả năng giải thích. |

## 16. Ranh giới trách nhiệm

| Thành phần | Được làm | Không được làm |
| --- | --- | --- |
| Frontend | Render form, gọi API, hiển thị XAI | Tự tính prediction hoặc sửa xác suất. |
| Backend | Validate, phân quyền, điều phối, lưu dữ liệu | Tự preprocess thủ công ngoài AI pipeline. |
| AI runtime | Preprocess, predict, explain | Truy cập trực tiếp dữ liệu user ngoài input được truyền vào. |
| Database | Lưu dữ liệu, version, log | Chứa business logic phức tạp thay service layer. |
| LLM recommendation | Gợi ý mềm sau prediction | Thay đổi nhãn dự đoán hoặc bịa metric. |

## 17. Kiến trúc MVP đề xuất để bắt đầu code

1. Dựng `ai/career_ai` trước để tạo `pipeline.joblib`.
2. Dựng PostgreSQL schema tối thiểu: user, student, survey response, model version, prediction, xai.
3. Dựng FastAPI với `/auth`, `/survey-templates/active`, `/predictions`.
4. Dựng frontend form khảo sát và trang kết quả.
5. Thêm dashboard counselor và admin sau khi prediction end-to-end đã chạy.

Đây là thứ tự giảm rủi ro: nếu AI artifact và prediction contract chưa ổn định, frontend/backend sẽ phải sửa nhiều lần.
