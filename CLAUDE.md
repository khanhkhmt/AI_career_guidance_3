# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project

HXAIB-XGB Career Guidance System — predicts career groups for Vietnamese high-school students using an XGBoost pipeline, with MI-derived explanations. Three active layers: `ai/` (model train + inference), `backend_django/` (Django REST Framework main backend), `model_service/` (FastAPI model-serving microservice), `frontend/` (React+Vite+TS), `infra/` (Postgres).

UI strings, survey questions, label names, and most user-facing copy are in Vietnamese — preserve diacritics when editing.

## Common commands

Full stack (Docker, recommended):
```bash
docker compose up --build                  # model-service :8001, backend :8000, frontend :5173, postgres :5432
docker compose --profile tools up --build  # also brings up Adminer on :5050
```

Model service (local):
```bash
pip install -r model_service/requirements.txt
python3 -m uvicorn model_service.main:app --port 8001 --reload
```

Django backend (local, SQLite at `data/career_guidance_django.db`):
```bash
pip install -r backend_django/requirements.txt
cd backend_django
python3 manage.py migrate
python3 manage.py seed_demo          # creates 3 demo users + 12 demo students
python3 manage.py runserver 0.0.0.0:8000
```

Frontend:
```bash
cd frontend && npm install && npm run dev      # dev server on :5173
cd frontend && npm run build                    # tsc -b && vite build
```

Model training / inference smoke test (run from repo root):
```bash
python3 -m ai.career_ai.train --dataset <path-to-csv> --output-dir ai/artifacts --model-version xgb_extended_best_v3
python3 -m ai.career_ai.inference --artifact-dir ai/artifacts/xgb_extended_best_v2 --sample-dataset <csv> --row 0
```

Demo accounts (seeded by `python3 manage.py seed_demo`): `student@example.com / student123`, `counselor@example.com / counselor123`, `admin@example.com / admin123`.

## Architecture

### Request flow (prediction)
```
frontend/src/features/survey/
    ↓ POST /api/v1/predictions
backend_django/apps/predictions/views.py → PredictionService (services.py)
    ↓ validate features via SurveyCatalogService (reads feature_schema.json directly — no joblib)
    ↓ httpx POST /internal/predict
model_service/api/routes.py → InferenceService → ai/career_ai/inference.py (predict_one)
    ↓ ExplanationService (_build_explanation heuristic on feature_ranking.csv)
    ↓ returns prediction + explanation JSON
backend_django persists PredictionResult + XAIExplanation → returns PredictionRead
    ↓
frontend/src/features/prediction-result/ renders chart + explanations
```

### Layer boundaries — CRITICAL

**Django (`backend_django/`) must NOT import `xgboost`, `shap`, `sklearn`, or `joblib`.**
All model inference goes through HTTP to `model_service/` via `apps/predictions/model_client.py`.
`SurveyCatalogService` (`apps/surveys/services.py`) reads `feature_schema.json` and `manifest.json` as plain JSON — never via `load_artifact()`.

**`model_service/` is the only layer that imports `ai.career_ai.*`.**
`InferenceService` wraps `load_artifact` + `predict_one`. `ExplanationService` is a port of the former `_build_explanation` heuristic. The model service exposes only internal endpoints (`/internal/*`) — the frontend never calls it directly.

**`ai/career_ai/` is frozen.** Do not modify `constants.py`, `data.py`, `inference.py`, or `train.py` without explicit approval. Never rename features, change their types, or retrain the model arbitrarily.

### The artifact contract
`ai/artifacts/<model_version>/pipeline.joblib` is a joblib-pickled dict bundle containing `{pipeline, feature_schema, id_to_label, label_names_vi, manifest}`. Active artifact is selected by env var `ACTIVE_ARTIFACT_DIR` (default: `ai/artifacts/xgb_extended_best_v2`, 45 features, `four_class` label policy).

**Feature-schema coupling spans four places:** `feature_schema["features"]` in the bundle must match (1) `apps/surveys/services.py::SurveyCatalogService` (survey template served to frontend), (2) `model_service/services/explanation_service.py` (explanation logic), (3) `apps/predictions/services.py::normalize_answers` (Django-side validation), and (4) `ai/career_ai/data.py::normalize_dataframe` (model-side preprocessing). Any feature add/rename/remove requires retraining and coordinated changes in all four places.

Confidence policy (`low_confidence_threshold=0.55`, `ambiguous_margin_threshold=0.10`) lives in `manifest.json` — `predict_one` reads it at inference time to populate `warning_flags`.

The explanation is **not real SHAP** — it is an MI-derived heuristic in `ExplanationService._build_explanation` (ported from the former `ai_runtime.py`). Keep this in mind before reusing explanation values for anything beyond UI display.

### Django app structure
`apps/accounts` → auth (custom User, SimpleJWT, role: student/counselor/admin)
`apps/students` → Student model, list/detail views
`apps/surveys` → SurveyResponse model, SurveyCatalogService (pure JSON reads)
`apps/predictions` → ModelVersion, PredictionResult, XAIExplanation; model_client.py (httpx); PredictionService
`apps/recommendations` → RecommendationService (text builder, no DB)
`apps/dashboard` → admin statistics + model-version list (counselor/admin only)
`common/exceptions.py` → AppError + app_exception_handler → envelope `{"error":{"code","message","details"}}`

DB schema managed by Django migrations (no Alembic). Survey responses and XAI explanations stored as JSONField. Seed data via `python3 manage.py seed_demo` (idempotent).

### Two model artifacts coexist
`xgb_auto_best_v1` (54 features) and `xgb_extended_best_v2` (45 features, current default) are both shipped. Switching `ACTIVE_ARTIFACT_DIR` is fine, but the survey template rendered to the frontend is derived from whichever artifact is active — never edit survey questions in isolation.

## Reference docs

`docs/` contains design specs in Vietnamese (`01_PROJECT_SPEC.md` through `08_SELECTED_FEATURES.md`, plus `CHAPTER_4_REVISED_SYSTEM_DESCRIPTION.md`). Migration docs: `docs/MIGRATION_ANALYSIS.md`, `docs/API_CONTRACT_AND_FEATURE_MAPPING.md`, `docs/MANUAL_TEST_CHECKLIST.md`. `AGENT_PROJECT_DESCRIPTION.md` at the repo root is the agent-targeted architecture guide.
