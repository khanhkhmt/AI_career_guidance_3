"""
Huấn luyện mô hình RandomForest phân loại nhóm ngành nghề.

Sử dụng dữ liệu từ data/training_data.csv (tạo bằng generate_data.py).
Lưu mô hình đã huấn luyện vào models/career_model.pkl.
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split, cross_val_score
from sklearn.metrics import classification_report, accuracy_score
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from generate_data import FEATURES, CAREER_GROUPS, generate_dataset

DATA_PATH  = os.path.join("data", "training_data.csv")
MODEL_PATH = os.path.join("models", "career_model.pkl")


def load_or_generate_data() -> pd.DataFrame:
    if os.path.exists(DATA_PATH):
        df = pd.read_csv(DATA_PATH)
        print(f"Đọc dữ liệu từ {DATA_PATH}  ({len(df)} mẫu)")
    else:
        print("Chưa có dữ liệu – đang tạo...")
        os.makedirs("data", exist_ok=True)
        df = generate_dataset()
        df.to_csv(DATA_PATH, index=False)
        print(f"Đã lưu {len(df)} mẫu → {DATA_PATH}")
    return df


def train(df: pd.DataFrame) -> Pipeline:
    X = df[FEATURES].values
    y = df["career_group"].values

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.2, random_state=42, stratify=y
    )

    pipeline = Pipeline([
        ("scaler", StandardScaler()),
        ("clf", RandomForestClassifier(
            n_estimators=300,
            max_depth=None,
            min_samples_split=4,
            min_samples_leaf=2,
            class_weight="balanced",
            random_state=42,
            n_jobs=-1,
        )),
    ])

    pipeline.fit(X_train, y_train)

    y_pred = pipeline.predict(X_test)
    acc = accuracy_score(y_test, y_pred)
    print(f"\nĐộ chính xác trên tập kiểm tra: {acc:.4f}")

    target_names = [CAREER_GROUPS[i] for i in sorted(CAREER_GROUPS)]
    print("\nBáo cáo phân loại:")
    print(classification_report(y_test, y_pred, target_names=target_names))

    cv_scores = cross_val_score(pipeline, X, y, cv=5, scoring="accuracy")
    print(f"Cross-validation (5-fold): {cv_scores.mean():.4f} ± {cv_scores.std():.4f}")

    return pipeline


def save_model(pipeline: Pipeline) -> None:
    os.makedirs("models", exist_ok=True)
    joblib.dump(pipeline, MODEL_PATH)
    print(f"\nĐã lưu mô hình → {MODEL_PATH}")


def load_model() -> Pipeline:
    """Load model; huấn luyện lại nếu chưa có file."""
    if not os.path.exists(MODEL_PATH):
        print("Chưa có mô hình – đang huấn luyện...")
        df = load_or_generate_data()
        pipeline = train(df)
        save_model(pipeline)
    else:
        pipeline = joblib.load(MODEL_PATH)
    return pipeline


if __name__ == "__main__":
    df = load_or_generate_data()
    pipeline = train(df)
    save_model(pipeline)
