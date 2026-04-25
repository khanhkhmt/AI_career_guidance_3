from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import joblib
import pandas as pd

from .data import load_dataset, normalize_dataframe


def load_artifact(artifact_dir: str | Path) -> dict[str, Any]:
    path = Path(artifact_dir) / "pipeline.joblib"
    if not path.exists():
        raise FileNotFoundError(f"Missing model artifact: {path}")
    return joblib.load(path)


def predict_one(bundle: dict[str, Any], features: dict[str, Any]) -> dict[str, Any]:
    feature_schema = bundle["feature_schema"]
    feature_names = feature_schema["features"]
    pipeline = bundle["pipeline"]
    id_to_label = {int(key): value for key, value in bundle["id_to_label"].items()}
    label_names_vi = bundle["label_names_vi"]

    row = pd.DataFrame([{feature: features.get(feature) for feature in feature_names}])
    row = normalize_dataframe(row)

    probabilities = pipeline.predict_proba(row[feature_names])[0]
    predicted_id = int(probabilities.argmax())
    predicted_label = id_to_label[predicted_id]

    probability_items = []
    for label_id, probability in enumerate(probabilities):
        label = id_to_label[int(label_id)]
        probability_items.append(
            {
                "label": label,
                "label_vi": label_names_vi[label],
                "probability": float(probability),
            }
        )
    probability_items.sort(key=lambda item: item["probability"], reverse=True)

    confidence = float(probability_items[0]["probability"])
    margin = confidence - float(probability_items[1]["probability"]) if len(probability_items) > 1 else confidence
    confidence_policy = bundle["manifest"].get("confidence_policy", {})
    warning_flags = []
    if confidence < confidence_policy.get("low_confidence_threshold", 0.55):
        warning_flags.append("low_confidence")
    if margin < confidence_policy.get("ambiguous_margin_threshold", 0.10):
        warning_flags.append("ambiguous_top_classes")

    return {
        "model_version": bundle["manifest"]["model_version"],
        "feature_set_version": feature_schema["feature_set_version"],
        "predicted_label": predicted_label,
        "predicted_label_vi": label_names_vi[predicted_label],
        "confidence": confidence,
        "probabilities": probability_items,
        "warning_flags": warning_flags,
    }


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a career model inference smoke test")
    parser.add_argument("--artifact-dir", required=True)
    parser.add_argument("--sample-dataset", required=True)
    parser.add_argument("--row", type=int, default=0)
    return parser.parse_args()


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = parse_args()
    bundle = load_artifact(args.artifact_dir)
    df = load_dataset(args.sample_dataset)
    features = df.iloc[args.row].to_dict()
    result = predict_one(bundle, features)
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
