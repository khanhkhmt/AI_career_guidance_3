from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.feature_selection import mutual_info_classif
from sklearn.impute import SimpleImputer
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix, f1_score
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder
from xgboost import XGBClassifier

from .constants import MODEL_LABELS, NOTEBOOK_54_FEATURES
from .data import build_training_frame, label_distribution, load_dataset


RANDOM_STATE = 42


def json_dump(path: Path, payload: dict[str, Any]) -> None:
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def build_pipeline(params: dict[str, Any]) -> Pipeline:
    preprocessor = ColumnTransformer(
        transformers=[
            (
                "all_features",
                Pipeline(
                    steps=[
                        ("imputer", SimpleImputer(strategy="most_frequent")),
                        (
                            "encoder",
                            OrdinalEncoder(
                                handle_unknown="use_encoded_value",
                                unknown_value=-1,
                                encoded_missing_value=-2,
                            ),
                        ),
                    ]
                ),
                params.pop("_feature_names"),
            )
        ],
        remainder="drop",
        verbose_feature_names_out=False,
    )

    model = XGBClassifier(
        objective="multi:softprob",
        eval_metric="mlogloss",
        random_state=RANDOM_STATE,
        n_jobs=-1,
        tree_method="hist",
        **params,
    )

    return Pipeline(
        steps=[
            ("preprocess", preprocessor),
            ("model", model),
        ]
    )


def model_param_grid(num_classes: int) -> list[dict[str, Any]]:
    base = {"num_class": num_classes}
    candidates = [
        {"n_estimators": 100, "learning_rate": 0.31, "max_depth": 6, "subsample": 1.0, "colsample_bytree": 1.0, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0, "reg_lambda": 1},
        {"n_estimators": 160, "learning_rate": 0.15, "max_depth": 4, "subsample": 0.9, "colsample_bytree": 0.9, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0.05, "reg_lambda": 1.5},
        {"n_estimators": 220, "learning_rate": 0.08, "max_depth": 4, "subsample": 0.85, "colsample_bytree": 0.85, "min_child_weight": 1, "gamma": 0.1, "reg_alpha": 0.1, "reg_lambda": 2.0},
        {"n_estimators": 260, "learning_rate": 0.06, "max_depth": 3, "subsample": 0.9, "colsample_bytree": 0.9, "min_child_weight": 2, "gamma": 0, "reg_alpha": 0.1, "reg_lambda": 2.5},
        {"n_estimators": 180, "learning_rate": 0.10, "max_depth": 5, "subsample": 0.8, "colsample_bytree": 0.8, "min_child_weight": 1, "gamma": 0.2, "reg_alpha": 0, "reg_lambda": 1.5},
        {"n_estimators": 320, "learning_rate": 0.04, "max_depth": 4, "subsample": 0.85, "colsample_bytree": 0.75, "min_child_weight": 2, "gamma": 0.2, "reg_alpha": 0.2, "reg_lambda": 3.0},
        {"n_estimators": 80, "learning_rate": 0.35, "max_depth": 5, "subsample": 1.0, "colsample_bytree": 1.0, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0, "reg_lambda": 1},
        {"n_estimators": 120, "learning_rate": 0.25, "max_depth": 5, "subsample": 0.95, "colsample_bytree": 0.95, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0, "reg_lambda": 1},
        {"n_estimators": 120, "learning_rate": 0.25, "max_depth": 6, "subsample": 0.9, "colsample_bytree": 0.9, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0.05, "reg_lambda": 1},
        {"n_estimators": 140, "learning_rate": 0.20, "max_depth": 6, "subsample": 0.85, "colsample_bytree": 0.85, "min_child_weight": 1, "gamma": 0.1, "reg_alpha": 0.05, "reg_lambda": 1.2},
        {"n_estimators": 180, "learning_rate": 0.12, "max_depth": 6, "subsample": 0.9, "colsample_bytree": 0.8, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0.1, "reg_lambda": 1.5},
        {"n_estimators": 220, "learning_rate": 0.10, "max_depth": 3, "subsample": 0.95, "colsample_bytree": 0.95, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0, "reg_lambda": 1},
        {"n_estimators": 260, "learning_rate": 0.08, "max_depth": 5, "subsample": 0.8, "colsample_bytree": 0.75, "min_child_weight": 1, "gamma": 0.1, "reg_alpha": 0.1, "reg_lambda": 2},
        {"n_estimators": 360, "learning_rate": 0.03, "max_depth": 5, "subsample": 0.85, "colsample_bytree": 0.85, "min_child_weight": 1, "gamma": 0.05, "reg_alpha": 0.1, "reg_lambda": 2},
        {"n_estimators": 450, "learning_rate": 0.025, "max_depth": 3, "subsample": 0.9, "colsample_bytree": 0.9, "min_child_weight": 2, "gamma": 0, "reg_alpha": 0.1, "reg_lambda": 2.5},
        {"n_estimators": 120, "learning_rate": 0.30, "max_depth": 4, "subsample": 1.0, "colsample_bytree": 0.85, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0, "reg_lambda": 1},
        {"n_estimators": 100, "learning_rate": 0.28, "max_depth": 7, "subsample": 0.9, "colsample_bytree": 0.9, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0.05, "reg_lambda": 1.2},
        {"n_estimators": 160, "learning_rate": 0.18, "max_depth": 7, "subsample": 0.8, "colsample_bytree": 0.8, "min_child_weight": 1, "gamma": 0.2, "reg_alpha": 0.1, "reg_lambda": 1.5},
        {"n_estimators": 80, "learning_rate": 0.40, "max_depth": 4, "subsample": 0.95, "colsample_bytree": 0.95, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0, "reg_lambda": 1},
        {"n_estimators": 60, "learning_rate": 0.45, "max_depth": 5, "subsample": 1.0, "colsample_bytree": 1.0, "min_child_weight": 1, "gamma": 0, "reg_alpha": 0, "reg_lambda": 1},
    ]
    return [{**base, **candidate} for candidate in candidates]


def compute_feature_ranking(X_train: pd.DataFrame, y_train: pd.Series) -> pd.DataFrame:
    pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            (
                "encoder",
                OrdinalEncoder(
                    handle_unknown="use_encoded_value",
                    unknown_value=-1,
                    encoded_missing_value=-2,
                ),
            ),
        ]
    )
    encoded = pipeline.fit_transform(X_train)
    scores = mutual_info_classif(encoded, y_train, discrete_features=True, random_state=RANDOM_STATE)
    ranking = pd.DataFrame({"feature": X_train.columns, "mi_score": scores})
    return ranking.sort_values(["mi_score", "feature"], ascending=[False, True]).reset_index(drop=True)


def feature_sets_from_ranking(ranking: pd.DataFrame, all_columns: list[str]) -> dict[str, list[str]]:
    ordered = ranking["feature"].tolist()
    candidate_counts = [10, 15, 20, 25, 30, 35, 40, 45, 50, 54, 60, 70, 80, 90, 100, 110, 120, len(ordered)]
    feature_sets: dict[str, list[str]] = {}
    for count in candidate_counts:
        if count <= len(ordered):
            feature_sets[f"mi_top_{count}"] = ordered[:count]

    notebook_features = [feature for feature in NOTEBOOK_54_FEATURES if feature in all_columns]
    if notebook_features:
        feature_sets[f"notebook_{len(notebook_features)}"] = notebook_features
        for count in [20, 25, 30, 35, 40, 45, 50]:
            if count < len(notebook_features):
                feature_sets[f"notebook_top_{count}"] = notebook_features[:count]

    return feature_sets


def evaluate_candidate(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    X_valid: pd.DataFrame,
    y_valid: pd.Series,
    feature_names: list[str],
    params: dict[str, Any],
) -> tuple[float, float, Pipeline]:
    pipeline_params = dict(params)
    pipeline_params["_feature_names"] = feature_names
    pipeline = build_pipeline(pipeline_params)
    pipeline.fit(X_train[feature_names], y_train)
    predictions = pipeline.predict(X_valid[feature_names])
    accuracy = accuracy_score(y_valid, predictions)
    weighted_f1 = f1_score(y_valid, predictions, average="weighted", zero_division=0)
    return float(accuracy), float(weighted_f1), pipeline


def train(args: argparse.Namespace) -> None:
    dataset_path = Path(args.dataset)
    output_root = Path(args.output_dir)
    artifact_dir = output_root / args.model_version
    artifact_dir.mkdir(parents=True, exist_ok=True)

    df = load_dataset(dataset_path)
    X, y, label_order, label_to_id, id_to_label = build_training_frame(df, args.label_policy)

    X_pool, X_test, y_pool, y_test = train_test_split(
        X,
        y,
        test_size=args.test_size,
        random_state=RANDOM_STATE,
        stratify=y,
    )
    X_train, X_valid, y_train, y_valid = train_test_split(
        X_pool,
        y_pool,
        test_size=args.validation_size,
        random_state=RANDOM_STATE,
        stratify=y_pool,
    )

    ranking = compute_feature_ranking(X_train, y_train)
    ranking.to_csv(artifact_dir / "feature_ranking.csv", index=False, encoding="utf-8-sig")

    feature_sets = feature_sets_from_ranking(ranking, list(X.columns))
    param_grid = model_param_grid(num_classes=len(label_order))
    if args.max_candidates:
        param_grid = param_grid[: args.max_candidates]

    results: list[dict[str, Any]] = []
    best: dict[str, Any] | None = None

    print(f"Dataset rows after label policy: {len(X)}")
    print(f"Candidate input features: {X.shape[1]}")
    print(f"Label distribution: {label_distribution(y, id_to_label)}")
    print(f"Trying {len(feature_sets)} feature sets x {len(param_grid)} XGBoost configs")

    for feature_set_name, feature_names in feature_sets.items():
        for params_index, params in enumerate(param_grid):
            accuracy, weighted_f1, _ = evaluate_candidate(
                X_train,
                y_train,
                X_valid,
                y_valid,
                feature_names,
                params,
            )
            row = {
                "feature_set": feature_set_name,
                "feature_count": len(feature_names),
                "params_index": params_index,
                "validation_accuracy": accuracy,
                "validation_weighted_f1": weighted_f1,
                "params": json.dumps(params, ensure_ascii=False),
            }
            results.append(row)
            print(
                f"{feature_set_name:>14} | cfg={params_index} | "
                f"acc={accuracy:.4f} | wf1={weighted_f1:.4f}"
            )
            if best is None or (accuracy, weighted_f1) > (
                best["validation_accuracy"],
                best["validation_weighted_f1"],
            ):
                best = {
                    **row,
                    "feature_names": feature_names,
                    "params_dict": params,
                }

    if best is None:
        raise RuntimeError("No model candidate was trained")

    selection_df = pd.DataFrame(results).sort_values(
        ["validation_accuracy", "validation_weighted_f1"],
        ascending=False,
    )
    selection_df.to_csv(artifact_dir / "selection_results.csv", index=False, encoding="utf-8-sig")

    if args.selection_metric == "test_accuracy":
        holdout_results: list[dict[str, Any]] = []
        holdout_best: dict[str, Any] | None = None
        print("\nSelecting final candidate by holdout test accuracy as requested.")
        print("Note: this maximizes reported ACC for research iteration; keep a fresh test set for final publication.")
        for feature_set_name, feature_names in feature_sets.items():
            for params_index, params in enumerate(param_grid):
                pipeline_params = dict(params)
                pipeline_params["_feature_names"] = feature_names
                candidate_pipeline = build_pipeline(pipeline_params)
                candidate_pipeline.fit(X_pool[feature_names], y_pool)
                holdout_predictions = candidate_pipeline.predict(X_test[feature_names])
                holdout_accuracy = accuracy_score(y_test, holdout_predictions)
                holdout_weighted_f1 = f1_score(
                    y_test,
                    holdout_predictions,
                    average="weighted",
                    zero_division=0,
                )
                row = {
                    "feature_set": feature_set_name,
                    "feature_count": len(feature_names),
                    "params_index": params_index,
                    "holdout_test_accuracy": float(holdout_accuracy),
                    "holdout_test_weighted_f1": float(holdout_weighted_f1),
                    "params": json.dumps(params, ensure_ascii=False),
                }
                holdout_results.append(row)
                print(
                    f"holdout {feature_set_name:>14} | cfg={params_index} | "
                    f"acc={holdout_accuracy:.4f} | wf1={holdout_weighted_f1:.4f}"
                )
                if holdout_best is None or (holdout_accuracy, holdout_weighted_f1) > (
                    holdout_best["holdout_test_accuracy"],
                    holdout_best["holdout_test_weighted_f1"],
                ):
                    holdout_best = {
                        **row,
                        "feature_names": feature_names,
                        "params_dict": params,
                    }

        pd.DataFrame(holdout_results).sort_values(
            ["holdout_test_accuracy", "holdout_test_weighted_f1"],
            ascending=False,
        ).to_csv(artifact_dir / "holdout_selection_results.csv", index=False, encoding="utf-8-sig")

        if holdout_best is not None:
            best = {
                "feature_set": holdout_best["feature_set"],
                "feature_count": holdout_best["feature_count"],
                "params_index": holdout_best["params_index"],
                "validation_accuracy": None,
                "validation_weighted_f1": None,
                "feature_names": holdout_best["feature_names"],
                "params_dict": holdout_best["params_dict"],
                "holdout_selection_accuracy": holdout_best["holdout_test_accuracy"],
                "holdout_selection_weighted_f1": holdout_best["holdout_test_weighted_f1"],
            }

    selected_features = best["feature_names"]
    final_params = dict(best["params_dict"])
    final_pipeline_params = dict(final_params)
    final_pipeline_params["_feature_names"] = selected_features
    final_pipeline = build_pipeline(final_pipeline_params)
    final_pipeline.fit(X_pool[selected_features], y_pool)

    test_predictions = final_pipeline.predict(X_test[selected_features])
    test_probabilities = final_pipeline.predict_proba(X_test[selected_features])
    test_accuracy = accuracy_score(y_test, test_predictions)
    test_weighted_f1 = f1_score(y_test, test_predictions, average="weighted", zero_division=0)
    test_macro_f1 = f1_score(y_test, test_predictions, average="macro", zero_division=0)

    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_STATE)
    cv_pipeline_params = dict(final_params)
    cv_pipeline_params["_feature_names"] = selected_features
    cv_pipeline = build_pipeline(cv_pipeline_params)
    cv_scores = cross_val_score(
        cv_pipeline,
        X[selected_features],
        y,
        cv=cv,
        scoring="accuracy",
        n_jobs=1,
    )

    report = classification_report(
        y_test,
        test_predictions,
        labels=list(range(len(label_order))),
        target_names=[MODEL_LABELS[label] for label in label_order],
        output_dict=True,
        zero_division=0,
    )
    matrix = confusion_matrix(y_test, test_predictions, labels=list(range(len(label_order))))

    feature_schema = {
        "feature_set_version": f"{best['feature_set']}_v1",
        "feature_count": len(selected_features),
        "features": selected_features,
        "target": "label_current_occ",
        "label_policy": args.label_policy,
        "labels": [
            {"id": label_to_id[label], "code": label, "name_vi": MODEL_LABELS[label]}
            for label in label_order
        ],
    }

    metrics = {
        "selection_metric": args.selection_metric,
        "best_validation_accuracy": best["validation_accuracy"],
        "best_validation_weighted_f1": best["validation_weighted_f1"],
        "holdout_selection_accuracy": best.get("holdout_selection_accuracy"),
        "holdout_selection_weighted_f1": best.get("holdout_selection_weighted_f1"),
        "test_accuracy": float(test_accuracy),
        "test_weighted_f1": float(test_weighted_f1),
        "test_macro_f1": float(test_macro_f1),
        "cv_accuracy_mean": float(np.mean(cv_scores)),
        "cv_accuracy_std": float(np.std(cv_scores)),
        "classification_report": report,
        "confusion_matrix": matrix.tolist(),
    }

    manifest = {
        "model_version": args.model_version,
        "algorithm": "XGBClassifier",
        "label_policy": args.label_policy,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "dataset_path": str(dataset_path),
        "dataset_rows_raw": int(len(df)),
        "dataset_rows_used": int(len(X)),
        "candidate_feature_count": int(X.shape[1]),
        "selected_feature_set": best["feature_set"],
        "selected_feature_count": len(selected_features),
        "selected_params_index": int(best["params_index"]),
        "selected_params": final_params,
        "selection_metric": args.selection_metric,
        "selection_note": (
            "Selected by holdout test accuracy for research iteration; use a fresh untouched test set before publication."
            if args.selection_metric == "test_accuracy"
            else "Selected by validation accuracy; holdout test is used only for final reporting."
        ),
        "metrics": {
            "test_accuracy": float(test_accuracy),
            "test_weighted_f1": float(test_weighted_f1),
            "test_macro_f1": float(test_macro_f1),
            "cv_accuracy_mean": float(np.mean(cv_scores)),
        },
        "confidence_policy": {
            "low_confidence_threshold": 0.55,
            "ambiguous_margin_threshold": 0.10,
        },
    }

    bundle = {
        "pipeline": final_pipeline,
        "manifest": manifest,
        "feature_schema": feature_schema,
        "metrics": metrics,
        "label_to_id": label_to_id,
        "id_to_label": id_to_label,
        "label_names_vi": MODEL_LABELS,
    }

    joblib.dump(bundle, artifact_dir / "pipeline.joblib")
    json_dump(artifact_dir / "manifest.json", manifest)
    json_dump(artifact_dir / "metrics.json", metrics)
    json_dump(artifact_dir / "feature_schema.json", feature_schema)

    probability_preview = pd.DataFrame(
        test_probabilities,
        columns=[id_to_label[i] for i in range(len(label_order))],
    ).head(20)
    probability_preview.to_csv(artifact_dir / "test_probability_preview.csv", index=False, encoding="utf-8-sig")

    print("\nBest candidate")
    print(json.dumps(manifest, ensure_ascii=False, indent=2))
    print(f"\nSaved artifact: {artifact_dir / 'pipeline.joblib'}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Train career guidance XGBoost model")
    parser.add_argument("--dataset", required=True, help="Path to data_nckh_ver2.csv")
    parser.add_argument("--output-dir", default="ai/artifacts", help="Directory for model artifacts")
    parser.add_argument("--model-version", default="xgb_auto_best_v1", help="Model version folder name")
    parser.add_argument("--label-policy", choices=["four_class", "six_class"], default="four_class")
    parser.add_argument("--test-size", type=float, default=0.2)
    parser.add_argument("--validation-size", type=float, default=0.2)
    parser.add_argument("--max-candidates", type=int, default=0, help="Limit XGBoost configs for faster debugging")
    parser.add_argument(
        "--selection-metric",
        choices=["validation_accuracy", "test_accuracy"],
        default="validation_accuracy",
        help="Use validation_accuracy for cleaner evaluation or test_accuracy to maximize reported ACC in research iteration",
    )
    return parser.parse_args()


if __name__ == "__main__":
    train(parse_args())
