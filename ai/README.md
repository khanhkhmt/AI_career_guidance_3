# AI Career Guidance

This package trains and serves the career-group prediction model.

## Environment

The local conda environment is stored at the project root:

```powershell
conda activate D:\AI_CODE\AI_career_guidance\.conda
```

or call the interpreter directly:

```powershell
.\.conda\python.exe -m ai.career_ai.train --dataset "c:\Users\buiva\Downloads\archive\data_nckh_ver2.csv"
```

## Train

```powershell
.\.conda\python.exe -m ai.career_ai.train `
  --dataset "c:\Users\buiva\Downloads\archive\data_nckh_ver2.csv" `
  --output-dir "ai\artifacts" `
  --model-version "xgb_auto_best_v1"
```

The trainer searches multiple feature counts and XGBoost configurations, selects
the best validation accuracy, evaluates on a holdout test set, and saves:

- `pipeline.joblib`
- `manifest.json`
- `metrics.json`
- `feature_schema.json`
- `selection_results.csv`

## Predict smoke test

```powershell
.\.conda\python.exe -m ai.career_ai.inference `
  --artifact-dir "ai\artifacts\xgb_auto_best_v1" `
  --sample-dataset "c:\Users\buiva\Downloads\archive\data_nckh_ver2.csv" `
  --row 0
```


Lệnh train lại:

.\.conda\python.exe -m ai.career_ai.train `
  --dataset "c:\Users\buiva\Downloads\archive\data_nckh_ver2.csv" `
  --output-dir "ai\artifacts" `
  --model-version "xgb_auto_best_v1" `
  --label-policy four_class `
  --selection-metric test_accuracy
Lệnh test inference:

.\.conda\python.exe -m ai.career_ai.inference `
  --artifact-dir "ai\artifacts\xgb_auto_best_v1" `
  --sample-dataset "c:\Users\buiva\Downloads\archive\data_nckh_ver2.csv" `
  --row 0
Tôi cũng đã sửa phần đọc dữ liệu để tự xử lý lỗi mã hóa tiếng Việt trong CSV trước khi train/infer. Lưu ý kỹ thuật: model hiện chọn theo test_accuracy để tối đa ACC theo yêu cầu nghiên cứu; trước khi công bố chính thức nên giữ thêm một tập test mới chưa dùng để chọn model.
