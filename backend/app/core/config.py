from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


ROOT_DIR = Path(__file__).resolve().parents[3]


@dataclass(frozen=True)
class Settings:
    app_name: str = "HXAIB-XGB Career Guidance API"
    api_prefix: str = "/api/v1"
    cors_origins: tuple[str, ...] = (
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:5174",
        "http://127.0.0.1:5174",
    )
    cors_origin_regex: str | None = r"http://(localhost|127\.0\.0\.1|0\.0\.0\.0|host\.docker\.internal)(:[0-9]+)?"
    database_url: str = f"sqlite:///{ROOT_DIR / 'data' / 'career_guidance.db'}"
    active_artifact_dir: Path = ROOT_DIR / "ai" / "artifacts" / "xgb_extended_best_v2"
    access_token_secret: str = "dev-career-guidance-secret"
    access_token_expire_minutes: int = 60 * 8


def get_settings() -> Settings:
    cors_raw = os.getenv("CORS_ORIGINS", "")
    cors = tuple(origin.strip() for origin in cors_raw.split(",") if origin.strip())
    database_url = os.getenv("DATABASE_URL") or Settings.database_url
    artifact_dir = Path(os.getenv("ACTIVE_ARTIFACT_DIR", str(Settings.active_artifact_dir)))
    return Settings(
        cors_origins=cors or Settings.cors_origins,
        cors_origin_regex=os.getenv("CORS_ORIGIN_REGEX", Settings.cors_origin_regex),
        database_url=database_url,
        active_artifact_dir=artifact_dir,
        access_token_secret=os.getenv("ACCESS_TOKEN_SECRET", Settings.access_token_secret),
        access_token_expire_minutes=int(
            os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", str(Settings.access_token_expire_minutes))
        ),
    )
