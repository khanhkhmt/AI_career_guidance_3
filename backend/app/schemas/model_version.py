from __future__ import annotations

from pydantic import BaseModel


class ModelVersionRead(BaseModel):
    id: str
    version: str
    feature_set_version: str
    artifact_uri: str
    metrics: dict
    config: dict
    is_active: bool
