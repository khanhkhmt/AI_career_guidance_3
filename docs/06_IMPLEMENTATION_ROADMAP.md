# 06. Lộ Trình Triển Khai

## Giai đoạn 0: Chuẩn hóa tài liệu và nguồn dữ liệu

Kết quả cần có:

- Dataset được đặt vào thư mục dự án hoặc data storage rõ ràng.
- Notebook baseline được lưu hoặc chuyển thành script train.
- Quyết định rõ MVP dùng 4 lớp hay thử nghiệm 6 lớp.
- Xác nhận feature set baseline 54 feature hoặc tạo form rút gọn.

Definition of done:

- Có `data_version`.
- Có `feature_set_version`.
- Có label mapping chính thức.
- Có danh sách cột drop và lý do.

## Giai đoạn 1: AI baseline production

Việc cần làm:

1. Tạo package `ai/career_ai`.
2. Chuyển preprocessing notebook thành `Pipeline`.
3. Tạo CLI train.
4. Lưu `pipeline.joblib`.
5. Lưu `manifest.json`, `metrics.json`, `label_mapping.json`.
6. Tạo hàm `predict(features)`.
7. Tạo SHAP local/global explanation.
8. Viết test inference contract.

Definition of done:

- Train lại được model từ CSV.
- Inference không phụ thuộc thứ tự key trong JSON.
- Unknown category không crash.
- Output trả đúng schema trong `02_AI_MODEL_GUIDE.md`.

## Giai đoạn 2: Backend MVP

Việc cần làm:

1. Tạo FastAPI project.
2. Tạo SQLAlchemy models và Alembic migrations.
3. Tạo auth JWT và RBAC.
4. Tạo API student/survey/prediction.
5. Tích hợp AI runtime local.
6. Lưu prediction result và XAI vào PostgreSQL.
7. Tạo admin API xem model version.
8. Viết backend tests.

Definition of done:

- `/api/v1/predictions` chạy end-to-end.
- Dự đoán được lưu cùng model version, feature set và input snapshot.
- Student không truy cập được dữ liệu người khác.
- Admin xem được model active.

## Giai đoạn 3: Frontend MVP

Việc cần làm:

1. Tạo React + TypeScript project.
2. Tạo auth flow.
3. Tạo survey form schema-driven.
4. Tạo trang kết quả prediction.
5. Tạo biểu đồ xác suất.
6. Tạo danh sách XAI feature impact.
7. Tạo dashboard cố vấn.
8. Tạo trang admin model.

Definition of done:

- Học sinh điền khảo sát và xem kết quả hoàn chỉnh.
- Cố vấn xem được danh sách học sinh và lọc confidence thấp.
- Admin xem model version và metric.
- UI hiển thị cảnh báo khi confidence thấp hoặc ambiguous.

## Giai đoạn 4: Recommendation layer tùy chọn

Việc cần làm:

1. Tạo endpoint `/api/v1/recommendations`.
2. Dùng prediction result + XAI làm input.
3. Sinh gợi ý kỹ năng, môn học, hoạt động và câu hỏi tư vấn.
4. Thêm guardrail không khẳng định tuyệt đối.
5. Lưu recommendation vào DB nếu cần.

Definition of done:

- Recommendation không tự thay đổi nhãn dự đoán.
- Không bịa xác suất.
- Có cảnh báo khi model confidence thấp.

## Giai đoạn 5: Đánh giá và cải thiện model

Việc cần làm:

1. Thử nghiệm 6-class model.
2. So sánh class weighting, resampling hoặc hierarchical classifier.
3. Đánh giá macro F1 và per-class recall.
4. Calibrate probability nếu xác suất chưa ổn.
5. Theo dõi drift theo thời gian.

Definition of done:

- Có báo cáo so sánh model version.
- Quyết định model active dựa trên metric và phạm vi tư vấn.
- Dashboard admin hiển thị metric theo model version.

## Checklist trước demo

- Backend chạy được với PostgreSQL local.
- Có ít nhất một model active.
- Có survey template active.
- Có user mẫu cho student, counselor, admin.
- Có prediction demo lưu trong database.
- Frontend hiển thị đủ nhãn, xác suất, XAI và warning.
- README trỏ đúng các file hướng dẫn.

## Checklist trước triển khai thực tế

- Kiểm tra rò rỉ dữ liệu tương lai trong feature.
- Kiểm tra quyền truy cập dữ liệu học sinh.
- Backup database.
- Ẩn thông tin định danh trong dữ liệu dùng cho nghiên cứu.
- Có quy trình retrain/versioning.
- Có câu chữ disclaimers rõ: hệ thống hỗ trợ tư vấn, không thay thế chuyên gia.
