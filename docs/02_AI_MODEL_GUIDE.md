# 02. Hướng Dẫn Code AI Model Layer

Tài liệu này hướng dẫn xây AI package thay thế notebook rời rạc bằng pipeline có thể train, lưu version, inference và giải thích nhất quán.

## 1. Mục tiêu AI layer

AI layer nhận dữ liệu khảo sát/hồ sơ học sinh, chuẩn hóa đúng schema, chạy pipeline Hybrid XGBoost và trả về:

- `predicted_label`: nhóm ngành dự đoán.
- `probabilities`: xác suất từng nhóm ngành.
- `confidence`: xác suất cao nhất.
- `top_features_positive`: các yếu tố đẩy dự đoán lên.
- `top_features_negative`: các yếu tố kéo dự đoán xuống.
- `model_version`.
- `feature_set_version`.
- `warning_flags`: cảnh báo confidence thấp, input thiếu, dữ liệu ngoài phân phối.

## 2. Không copy nguyên notebook vào production

Notebook ver5 là baseline nghiên cứu, nhưng production cần chỉnh:

- Dùng `Pipeline`/`ColumnTransformer` để đóng gói preprocessing.
- Không dùng `LabelEncoder` trực tiếp cho feature nominal nếu không có thứ tự thật.
- Lưu full pipeline bằng `joblib`.
- Lưu feature order, label mapping và training config.
- Không hard-code mapping trong route backend.
- Không âm thầm bỏ lớp Nghệ thuật/Nghiên cứu mà không ghi metadata.

## 3. Cấu trúc thư mục AI

```text
ai/
  career_ai/
    __init__.py
    data_schema.py          # Feature schema, label mapping, validators
    feature_sets.py         # Danh sách feature theo version
    preprocessing.py        # Build ColumnTransformer/Pipeline
    train.py                # CLI train model
    evaluate.py             # Metric, report, confusion matrix
    inference.py            # Load artifact và predict
    explain.py              # SHAP global/local explanation
    registry.py             # Model registry local/PostgreSQL
    metrics.py              # Metric helper
    io.py                   # Read/write dataset, artifact
  configs/
    model_baseline_xgb_v1.yaml
  artifacts/
    model_v1/
      pipeline.joblib
      manifest.json
      label_mapping.json
      feature_schema.json
      global_explanation.json
      metrics.json
  tests/
    test_schema.py
    test_preprocessing.py
    test_inference_contract.py
```

## 4. Data contract

### Target

Target gốc: `label_current_occ`.

Baseline MVP dùng 4 lớp:

| Internal code | Nhóm ngành |
| --- | --- |
| `engineering_technology` | Kĩ thuật, công nghệ |
| `social` | Xã hội |
| `management` | Quản lý |
| `clerical_office` | Nghiệp vụ |

Các lớp cần mở rộng:

| Internal code | Nhóm ngành | Lý do chưa nên dùng ngay |
| --- | --- | --- |
| `art_creative` | Nghệ thuật | Dataset chỉ có 44 mẫu. |
| `research_science` | Nghiên cứu | Dataset chỉ có 49 mẫu. |

### Feature set baseline

Feature set version: `fs_xgb_54_v1`.

Nguồn: cell 16 của notebook ver5. Danh sách đầy đủ nằm trong [00_SOURCE_ANALYSIS.md](00_SOURCE_ANALYSIS.md).

Quyết định:

- Dùng `fs_xgb_54_v1` để tái lập baseline notebook.
- Có thể tạo `fs_short_25_v1` sau này nếu cần form ngắn, nhưng phải benchmark lại.

## 5. Tiền xử lý dữ liệu

### 5.1 Unicode normalization

Áp dụng cho mọi chuỗi đầu vào:

```python
import unicodedata

def normalize_text(value: str | None) -> str | None:
    if value is None:
        return None
    value = value.replace("\xa0", " ").strip()
    return unicodedata.normalize("NFC", value)
```

### 5.2 Missing values

Baseline notebook drop 5 cột thiếu nhiều. Production cần:

- Drop theo `feature_set_version`, không drop ngẫu nhiên trong code.
- Với feature bắt buộc của form, frontend/backend phải validate trước khi predict.
- Với feature optional, dùng `SimpleImputer(strategy="most_frequent")`.

### 5.3 Encoding

Tách cột thành 2 nhóm:

- Ordinal features: có thang đo thật.
  - GPA.
  - Tần suất.
  - Mức ảnh hưởng.
  - Mức đồng ý.
  - Điểm sở thích 1-5.
- Nominal features: không có thứ tự thật.
  - Giới tính.
  - Môn yêu thích.
  - Nghề cha mẹ.
  - Nhóm kỹ năng dạng chọn nhóm ngành.

Đề xuất:

```python
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, OrdinalEncoder
from xgboost import XGBClassifier

preprocessor = ColumnTransformer(
    transformers=[
        ("ordinal", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OrdinalEncoder(
                categories=ordinal_categories,
                handle_unknown="use_encoded_value",
                unknown_value=-1,
            )),
        ]), ordinal_cols),
        ("nominal", Pipeline([
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("encoder", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]), nominal_cols),
    ],
    remainder="drop",
)

pipeline = Pipeline([
    ("preprocess", preprocessor),
    ("model", XGBClassifier(
        n_estimators=100,
        learning_rate=0.31,
        max_depth=6,
        subsample=1.0,
        colsample_bytree=1.0,
        eval_metric="mlogloss",
        random_state=42,
        n_jobs=-1,
    )),
])
```

## 6. Training flow

CLI đề xuất:

```bash
python -m career_ai.train \
  --dataset data/raw/data_nckh_ver2.csv \
  --config ai/configs/model_baseline_xgb_v1.yaml \
  --output ai/artifacts/model_v1
```

Luồng training:

1. Load dataset.
2. Normalize text.
3. Validate schema.
4. Apply feature set.
5. Apply label policy:
   - `four_class_baseline`: bỏ Nghệ thuật/Nghiên cứu như notebook.
   - `six_class_experimental`: giữ 6 lớp, dùng class weight/resampling nếu đánh giá tốt hơn.
6. Stratified split 80/20.
7. Fit pipeline.
8. Evaluate:
   - Accuracy.
   - Macro F1.
   - Weighted F1.
   - Per-class precision/recall/F1.
   - Confusion matrix.
   - 5-fold Stratified CV.
9. Generate global SHAP summary.
10. Save artifact.
11. Register model version.

## 7. Artifact manifest

Mỗi model version phải có `manifest.json`:

```json
{
  "model_version": "xgb_baseline_4class_v1",
  "feature_set_version": "fs_xgb_54_v1",
  "dataset_version": "data_nckh_ver2_2026_04_26",
  "label_policy": "four_class_baseline",
  "trained_at": "2026-04-26T00:00:00+07:00",
  "framework": {
    "python": "3.12",
    "xgboost": "required",
    "scikit_learn": "required"
  },
  "metrics": {
    "accuracy": 0.7695,
    "weighted_f1": 0.7508,
    "macro_f1": 0.60,
    "cv_accuracy_mean": 0.7250
  },
  "classes": [
    "engineering_technology",
    "social",
    "management",
    "clerical_office"
  ],
  "confidence_policy": {
    "low_confidence_threshold": 0.55,
    "ambiguous_margin_threshold": 0.10
  }
}
```

## 8. Inference contract

Input cho AI runtime:

```json
{
  "student_id": "uuid",
  "feature_set_version": "fs_xgb_54_v1",
  "features": {
    "Q5P1_cat_gender": "Nữ",
    "Q6P2O1_cat_engineering_technology_interest": 5
  }
}
```

Output:

```json
{
  "model_version": "xgb_baseline_4class_v1",
  "feature_set_version": "fs_xgb_54_v1",
  "predicted_label": "social",
  "predicted_label_vi": "Xã hội",
  "confidence": 0.78,
  "probabilities": {
    "engineering_technology": 0.11,
    "social": 0.78,
    "management": 0.07,
    "clerical_office": 0.04
  },
  "warning_flags": [],
  "local_explanation": {
    "positive": [
      {
        "feature": "Q6P2O4_cat_social_service_interest",
        "display_name": "Mức quan tâm nhóm xã hội",
        "value": 5,
        "impact": 0.18
      }
    ],
    "negative": [
      {
        "feature": "Q6P2O1_cat_engineering_technology_interest",
        "display_name": "Mức quan tâm kỹ thuật",
        "value": 1,
        "impact": -0.08
      }
    ]
  }
}
```

## 9. XAI design

### 9.1 Giải thích toàn cục

Tính theo model version:

- Mean absolute SHAP value theo feature.
- Top 20 feature quan trọng nhất.
- Per-class feature importance nếu dùng multi-class SHAP.
- Lưu vào `global_explanation.json` và bảng `model_versions.global_explanation`.

### 9.2 Giải thích cục bộ

Tính cho từng prediction:

- Chọn class được dự đoán.
- Lấy top 5 feature có SHAP dương.
- Lấy top 5 feature có SHAP âm.
- Map feature code sang tên hiển thị tiếng Việt.
- Lưu raw impact vào JSONB, frontend hiển thị dạng danh sách/biểu đồ.

### 9.3 Ngôn ngữ giải thích

Không viết:

- "Em chắc chắn phù hợp với ngành X."
- "Em không nên chọn ngành Y."

Nên viết:

- "Trong dữ liệu hiện tại, các yếu tố sau làm mô hình nghiêng về nhóm X."
- "Kết quả có độ tin cậy thấp, nên cần trao đổi thêm với cố vấn."

## 10. Confidence policy

Đề xuất MVP:

- `confidence < 0.55`: low confidence.
- `top1_probability - top2_probability < 0.10`: ambiguous.
- Nếu low confidence hoặc ambiguous, backend trả `warning_flags`, frontend hiển thị cần tư vấn thêm.

## 11. Optional LLM recommendation

LLM không được thay model phân loại. LLM chỉ dùng sau `/predict` để diễn giải mềm hơn:

Input cho LLM:

- Nhóm dự đoán.
- Top 3 xác suất.
- Top feature ảnh hưởng.
- Mục tiêu học sinh.
- Quy tắc an toàn ngôn ngữ.

Output:

- Một số nhóm ngành cụ thể có thể tìm hiểu.
- Kỹ năng nên phát triển.
- Môn học/hoạt động nên chú ý.
- Câu hỏi gợi ý để trao đổi với cố vấn.

Không cho LLM tự bịa xác suất hoặc tự thay nhãn dự đoán.

## 12. Test bắt buộc

- `test_schema_required_features`: thiếu feature bắt buộc phải lỗi rõ.
- `test_unknown_category`: category mới không làm crash inference.
- `test_feature_order_stability`: thay thứ tự input JSON vẫn cho vector đúng.
- `test_artifact_load`: load `pipeline.joblib` và predict được.
- `test_probability_sum`: tổng xác suất xấp xỉ 1.
- `test_low_confidence_flag`: confidence thấp sinh warning.
- `test_explanation_contract`: local explanation có đúng field frontend cần.
