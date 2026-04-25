from __future__ import annotations

import unicodedata
from pathlib import Path

import pandas as pd

from .constants import (
    FOUR_CLASS_LABEL_ORDER,
    HIGH_MISSING_OR_OPTIONAL_DROP_COLUMNS,
    LEAKAGE_OR_UNSTABLE_DROP_COLUMNS,
    RAW_LABEL_TO_CODE,
    SIX_CLASS_LABEL_ORDER,
    TARGET_COLUMN,
)


def fix_mojibake(value: object) -> object:
    if not isinstance(value, str):
        return value

    value = value.replace("\xa0", " ").strip()
    value = unicodedata.normalize("NFC", value)
    try:
        repaired = value.encode("latin1").decode("utf-8")
    except UnicodeError:
        return value

    bad_original = sum(value.count(token) for token in ("Ã", "Ä", "Æ", "áº", "á»"))
    bad_repaired = sum(repaired.count(token) for token in ("Ã", "Ä", "Æ", "áº", "á»"))
    if bad_repaired < bad_original:
        return unicodedata.normalize("NFC", repaired.strip())
    return value


def normalize_dataframe(df: pd.DataFrame) -> pd.DataFrame:
    normalized = df.copy()
    object_cols = normalized.select_dtypes(include=["object", "string", "category"]).columns
    for column in object_cols:
        normalized[column] = normalized[column].map(fix_mojibake)
    normalized.columns = [str(column).strip() for column in normalized.columns]
    return normalized


def load_dataset(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    return normalize_dataframe(df)


def infer_label_code(raw_label: object) -> str | None:
    if not isinstance(raw_label, str):
        return None
    label = str(fix_mojibake(raw_label)).lower()

    exact = RAW_LABEL_TO_CODE.get(str(fix_mojibake(raw_label)))
    if exact:
        return exact

    # The source CSV contains a few Windows/Vietnamese mojibake variants. These
    # keyword checks keep the target mapping stable without depending on exact
    # accent restoration.
    if "kiến trúc" in label or "cơ khí" in label or "công ngh" in label:
        return "engineering_technology"
    if "viết văn" in label or "họa sĩ" in label or "nghệ thuật" in label:
        return "art_creative"
    if "toán học" in label or "tâm lí" in label or "khoa h" in label:
        return "research_science"
    if "giáo viên" in label or "công tác xã" in label or "xã hội" in label or "xă h" in label:
        return "social"
    if "tiếp thị" in label or "bán hàng" in label or "quản trị" in label or "quản lý" in label:
        return "management"
    if "thư kí" in label or "kiểm toán" in label or "kế toán" in label or "hành chính" in label:
        return "clerical_office"
    return None


def build_training_frame(
    df: pd.DataFrame,
    label_policy: str,
) -> tuple[pd.DataFrame, pd.Series, list[str], dict[str, int], dict[int, str]]:
    if TARGET_COLUMN not in df.columns:
        raise ValueError(f"Missing target column: {TARGET_COLUMN}")

    work = df.copy()
    work["_label_code"] = work[TARGET_COLUMN].map(infer_label_code)
    missing_labels = sorted(set(work.loc[work["_label_code"].isna(), TARGET_COLUMN].dropna()))
    if missing_labels:
        raise ValueError(f"Unknown target labels: {missing_labels}")

    if label_policy == "four_class":
        label_order = FOUR_CLASS_LABEL_ORDER
        work = work[work["_label_code"].isin(label_order)].copy()
    elif label_policy == "six_class":
        label_order = SIX_CLASS_LABEL_ORDER
    else:
        raise ValueError("label_policy must be 'four_class' or 'six_class'")

    label_to_id = {label: index for index, label in enumerate(label_order)}
    id_to_label = {index: label for label, index in label_to_id.items()}

    y = work["_label_code"].map(label_to_id).astype(int)

    drop_columns = [
        TARGET_COLUMN,
        "_label_code",
        *HIGH_MISSING_OR_OPTIONAL_DROP_COLUMNS,
        *LEAKAGE_OR_UNSTABLE_DROP_COLUMNS,
    ]
    existing_drop_columns = [column for column in drop_columns if column in work.columns]
    X = work.drop(columns=existing_drop_columns)

    X = X.replace("", pd.NA)
    X = X.reset_index(drop=True)
    y = y.reset_index(drop=True)

    return X, y, label_order, label_to_id, id_to_label


def label_distribution(y: pd.Series, id_to_label: dict[int, str]) -> dict[str, int]:
    counts = y.value_counts().sort_index()
    return {id_to_label[int(label_id)]: int(count) for label_id, count in counts.items()}
