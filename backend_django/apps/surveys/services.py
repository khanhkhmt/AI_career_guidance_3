from __future__ import annotations

import json
import threading
from pathlib import Path
from typing import Any, Literal

from django.conf import settings

from common.exceptions import AppError

Language = Literal["vi", "en"]

_LABELS_DIR = Path(__file__).resolve().parent / "labels"
_LABEL_CACHE: dict[str, dict[str, Any]] = {}
_LABEL_LOCK = threading.Lock()


def _load_labels(language: str) -> dict[str, Any]:
    """Return cached labels for ``language``; fall back to ``vi`` for unknown values."""

    lang = language if language in ("vi", "en") else "vi"
    cached = _LABEL_CACHE.get(lang)
    if cached is not None:
        return cached
    with _LABEL_LOCK:
        cached = _LABEL_CACHE.get(lang)
        if cached is not None:
            return cached
        path = _LABELS_DIR / f"{lang}.json"
        with path.open(encoding="utf-8") as fh:
            cached = json.load(fh)
        _LABEL_CACHE[lang] = cached
        return cached


def _vi_options(group: str) -> list[str]:
    return list(_load_labels("vi")["options"][group])


# Legacy module-level constants — kept for backwards compatibility with any
# external import. The canonical source-of-truth is now ``labels/vi.json``.
FEATURE_LABELS: dict[str, str] = dict(_load_labels("vi")["features"])
CAREER_OPTIONS: list[str] = _vi_options("career")
SUBJECT_OPTIONS: list[str] = _vi_options("subject")
YES_NO_OPTIONS: list[str] = _vi_options("yes_no")
FREQUENCY_OPTIONS: list[str] = _vi_options("frequency")
AGREEMENT_OPTIONS: list[str] = _vi_options("agreement")
GENDER_OPTIONS: list[str] = _vi_options("gender")


def display_name(feature: str, language: str = "vi") -> str:
    """Resolve a feature key to its localized label, falling back to the key itself."""

    features = _load_labels(language).get("features", {})
    return features.get(feature, feature)


def _localized_options(group: str, language: str) -> list[dict[str, str]]:
    """Return options as ``[{"value": <canonical VI>, "label": <localized>}, ...]``.

    ``value`` is always the VI canonical string so that request bodies POSTed
    back to Django are identical regardless of UI language (proposal §1.7 / F2).
    ``label`` is what the UI displays — equal to ``value`` when language is VI.
    """

    vi_options = _load_labels("vi")["options"][group]
    localized_options = _load_labels(language)["options"].get(group, vi_options)
    if len(localized_options) != len(vi_options):
        # Safety: malformed translation file — fall back to VI display.
        localized_options = vi_options
    return [
        {"value": vi_options[i], "label": localized_options[i]}
        for i in range(len(vi_options))
    ]


class SurveyCatalogService:
    """Reads feature_schema.json directly (pure JSON — no joblib/xgboost import)."""

    def __init__(self, artifact_dir: Path | None = None) -> None:
        self._artifact_dir = artifact_dir or Path(settings.ACTIVE_ARTIFACT_DIR)
        self._schema: dict[str, Any] | None = None
        self._manifest: dict[str, Any] | None = None

    @property
    def feature_schema(self) -> dict[str, Any]:
        if self._schema is None:
            path = self._artifact_dir / "feature_schema.json"
            with path.open(encoding="utf-8") as fh:
                self._schema = json.load(fh)
        return self._schema

    @property
    def manifest(self) -> dict[str, Any]:
        if self._manifest is None:
            path = self._artifact_dir / "manifest.json"
            with path.open(encoding="utf-8") as fh:
                self._manifest = json.load(fh)
        return self._manifest

    def active_template(self, language: str = "vi") -> dict[str, Any]:
        schema = self.feature_schema
        features: list[str] = schema["features"]
        sections_localized = _load_labels(language).get("sections", {})
        vi_sections = _load_labels("vi")["sections"]

        def title(key: str) -> str:
            return sections_localized.get(key) or vi_sections[key]

        return {
            "template_id": "career_survey_v1",
            "feature_set_version": schema["feature_set_version"],
            "model_version": self.manifest["model_version"],
            "sections": [
                {
                    "title": title("profile"),
                    "description": None,
                    "fields": [self._field(f, language) for f in features if self._group(f) == "profile"],
                },
                {
                    "title": title("orientation"),
                    "description": None,
                    "fields": [self._field(f, language) for f in features if self._group(f) == "orientation"],
                },
                {
                    "title": title("skills"),
                    "description": None,
                    "fields": [self._field(f, language) for f in features if self._group(f) == "skills"],
                },
                {
                    "title": title("motivation"),
                    "description": None,
                    "fields": [self._field(f, language) for f in features if self._group(f) == "motivation"],
                },
            ],
        }

    def feature_names(self) -> list[str]:
        return list(self.feature_schema["features"])

    def normalize_answers(self, answers: dict[str, Any]) -> dict[str, Any]:
        required = self.feature_names()
        missing = [f for f in required if answers.get(f) in (None, "")]
        if missing:
            raise AppError(
                "FEATURE_SCHEMA_MISMATCH",
                "Input thiếu feature bắt buộc.",
                422,
                {"missing_features": missing},
            )
        return {f: answers.get(f) for f in required}

    def _field(self, feature: str, language: str) -> dict[str, Any]:
        label = display_name(feature, language)
        if feature == "Q5P1_cat_gender":
            return {"name": feature, "label": label, "type": "single_select", "required": True, "options": _localized_options("gender", language), "description": None}
        if "subject" in feature:
            return {"name": feature, "label": label, "type": "single_select", "required": True, "options": _localized_options("subject", language), "description": None}
        if feature in {"Q11P1_cat_most_successful_occ_from_guidance", "Q12P1_cat_parent_occ"}:
            return {"name": feature, "label": label, "type": "single_select", "required": True, "options": _localized_options("career", language), "description": None}
        if "job_changed" in feature or ("visit" in feature and "campus" in feature):
            return {"name": feature, "label": label, "type": "single_select", "required": True, "options": _localized_options("yes_no", language), "description": None}
        if "freq" in feature:
            return {"name": feature, "label": label, "type": "single_select", "required": True, "options": _localized_options("frequency", language), "description": None}
        return {"name": feature, "label": label, "type": "scale_1_5", "required": True, "options": _localized_options("agreement", language), "description": None}

    def _group(self, feature: str) -> str:
        if any(t in feature for t in ("gender", "subject", "parent_occ", "most_successful")):
            return "profile"
        if any(t in feature for t in ("visit", "guidance", "campus")):
            return "orientation"
        if any(t in feature for t in ("skill", "interest", "influence", "fit", "income")):
            return "skills"
        return "motivation"
