# 01. Đặc Tả Dự Án

## 1. Tên hệ thống

**HXAIB-XGB Career Guidance System**: hệ thống dự đoán nhóm ngành nghề có khả năng giải thích, dùng Hybrid XGBoost và XAI để hỗ trợ định hướng học tập sớm cho học sinh THPT.

## 2. Mục tiêu

Hệ thống dự đoán nhóm ngành nghề hiện tại phù hợp của học sinh dựa trên các thuộc tính hồi tưởng/liên quan đến năng lực số, đặc điểm cá nhân, sở thích, kỹ năng, môi trường học tập và hoạt động hướng nghiệp. Ngoài nhãn dự đoán, hệ thống phải giải thích những yếu tố làm tăng hoặc giảm khả năng học sinh thuộc một nhóm ngành nhất định.

Hệ thống là công cụ hỗ trợ ra quyết định, không thay thế giáo viên, cố vấn hướng nghiệp hoặc chuyên gia tư vấn.

## 3. Người dùng

| Vai trò | Nhu cầu chính | Quyền chính |
| --- | --- | --- |
| Học sinh | Nhập khảo sát, xem nhóm ngành phù hợp, xem lý do và gợi ý phát triển. | Tạo/cập nhật hồ sơ của mình, xem kết quả của mình. |
| Giáo viên/Cố vấn | Theo dõi học sinh, nhận diện trường hợp cần tư vấn, xem bằng chứng giải thích. | Xem học sinh được phân quyền, tạo ghi chú tư vấn, xem thống kê lớp/trường. |
| Quản trị viên | Quản lý tài khoản, danh mục, cấu hình mô hình và giám sát hệ thống. | Quản trị user, role, career group, survey template, model version. |

## 4. Phạm vi chức năng MVP

1. Đăng nhập và phân quyền 3 nhóm người dùng.
2. Tạo hồ sơ học sinh.
3. Nhập khảo sát theo schema cố định.
4. Gửi yêu cầu dự đoán.
5. Trả về:
   - Nhãn nhóm ngành dự đoán.
   - Xác suất từng nhóm ngành.
   - Confidence.
   - Top yếu tố ảnh hưởng tích cực/tiêu cực.
   - Cảnh báo khi confidence thấp.
6. Dashboard học sinh.
7. Dashboard giáo viên/cố vấn.
8. Quản lý model version và prediction history.
9. Lưu kết quả dự đoán và XAI để truy vết.

## 5. Kiến trúc 5 lớp

### 5.1 User Layer

Frontend web cung cấp giao diện cho học sinh, giáo viên/cố vấn và quản trị viên.

Chức năng:

- Form hồ sơ cá nhân.
- Form khảo sát định hướng.
- Trang kết quả dự đoán.
- Biểu đồ xác suất theo nhóm ngành.
- Danh sách yếu tố ảnh hưởng.
- Dashboard theo dõi lớp/trường.
- Trang quản trị user, role, danh mục và model.

### 5.2 Business Layer

Triển khai logic nghiệp vụ ở mức ứng dụng.

Module chính:

- **Career Orientation Dashboard**
  - Tổng hợp dự đoán từng học sinh.
  - Hiển thị xác suất theo nhóm ngành.
  - Phát hiện học sinh cần tư vấn sâu hơn.
  - Theo dõi lịch sử dự đoán.
- **XAI Reports**
  - Giải thích cục bộ cho từng học sinh.
  - Giải thích toàn cục theo model version.
  - Làm rõ feature làm tăng/giảm xác suất dự đoán.
  - Cung cấp bằng chứng hỗ trợ tư vấn.

### 5.3 AI Model Layer

Pipeline AI gồm:

1. Input validation.
2. Data cleaning.
3. Unicode normalization.
4. Missing value handling.
5. Feature encoding.
6. Feature selection.
7. Hybrid XGBoost inference.
8. Probability calibration nếu cần.
9. XAI explanation bằng SHAP.
10. Trả prediction payload cho backend.

Output:

- Dự báo xác suất theo từng nhóm ngành.
- Nhãn dự đoán cuối cùng.
- Giải thích cục bộ.
- Giải thích toàn cục theo model version.

### 5.4 Database Layer

PostgreSQL được dùng theo hướng Hybrid Relational-JSON.

- Relational tables cho dữ liệu lõi:
  - user, role, student, career group, survey template, prediction result.
- JSONB cho dữ liệu linh hoạt:
  - raw survey answer.
  - probability map.
  - local SHAP explanation.
  - global SHAP summary.
  - model config.
  - training/inference log.

### 5.5 Infrastructure Layer

MVP self-host:

- Docker Compose.
- PostgreSQL.
- FastAPI backend.
- Frontend React.
- Artifact storage local cho model.
- Background worker tùy chọn cho training/retraining.

Production mở rộng:

- Object storage cho model artifact.
- Queue cho training job.
- Monitoring cho API latency, prediction drift và data quality.
- Backup PostgreSQL định kỳ.

## 6. System Workflow

1. Người dùng thao tác trên frontend.
2. Frontend gửi HTTP/HTTPS request đến FastAPI backend.
3. Backend xác thực JWT, kiểm tra role và validate payload.
4. Backend đọc hồ sơ/khảo sát từ PostgreSQL hoặc ghi khảo sát mới.
5. Backend đóng gói dữ liệu theo `feature_set_version`.
6. Backend gọi AI runtime/service.
7. AI runtime thực hiện preprocessing đúng pipeline đã lưu.
8. Model Hybrid XGBoost sinh xác suất và nhãn dự đoán.
9. XAI module sinh local explanation và đính kèm global explanation reference.
10. Backend lưu prediction result, probability, XAI và inference log vào PostgreSQL.
11. Backend trả JSON cho frontend.
12. Frontend hiển thị kết quả, biểu đồ xác suất, giải thích và khuyến nghị tư vấn.

## 7. Nhóm ngành baseline

MVP kế thừa notebook ver5 với 4 nhóm:

| Code | Nhóm ngành | Ghi chú |
| --- | --- | --- |
| `engineering_technology` | Kĩ thuật, công nghệ | Baseline có 211 mẫu gốc. |
| `social` | Xã hội | Lớp lớn nhất, 753 mẫu gốc. |
| `management` | Quản lý | 133 mẫu gốc. |
| `clerical_office` | Nghiệp vụ | 117 mẫu gốc. |

Hai nhóm cần mở rộng khi có thêm dữ liệu:

- `art_creative`: Nghệ thuật.
- `research_science`: Nghiên cứu.

Không nên xóa hai nhóm này khỏi danh mục hệ thống. Chỉ model version MVP chưa hỗ trợ dự đoán ổn định cho hai nhóm này.

## 8. Non-Functional Requirements

| Yêu cầu | Chuẩn MVP |
| --- | --- |
| Tính đúng schema | Mọi request `/predict` phải validate đủ feature bắt buộc và đúng kiểu dữ liệu. |
| Tính truy vết | Mỗi prediction gắn `model_version`, `feature_set_version`, input snapshot và timestamp. |
| Tính giải thích | Prediction phải có local explanation; dashboard admin có global explanation. |
| Tính bảo mật | JWT, RBAC, hash password, audit log thao tác nhạy cảm. |
| Tính riêng tư | Không lộ dữ liệu học sinh giữa các role không có quyền. |
| Tính ổn định | API prediction trả lỗi rõ ràng nếu model artifact chưa sẵn sàng. |
| Tính bảo trì | Code chia module rõ: route, schema, service, repository, model runtime. |

## 9. Cấu trúc repo đề xuất

```text
AI_career_guidance/
  README.md
  docs/
  backend/
    app/
      api/
      core/
      db/
      models/
      schemas/
      services/
      repositories/
      tests/
    alembic/
    pyproject.toml
  ai/
    career_ai/
      data_schema.py
      preprocessing.py
      train.py
      inference.py
      explain.py
      registry.py
      metrics.py
    configs/
    artifacts/
    tests/
    pyproject.toml
  frontend/
    src/
      app/
      components/
      features/
      api/
      routes/
      stores/
      types/
      tests/
    package.json
  infra/
    docker-compose.yml
    postgres/
```

## 10. Nguyên tắc diễn giải kết quả

- Dùng ngôn ngữ hỗ trợ tư vấn, không khẳng định tuyệt đối.
- Không dùng kết quả model để giới hạn lựa chọn học tập của học sinh.
- Hiển thị xác suất top-k, không chỉ hiển thị một nhãn.
- Nếu confidence thấp, frontend phải nói rõ cần tư vấn thêm.
- XAI giải thích tương quan theo mô hình, không phải quan hệ nhân quả chắc chắn.
