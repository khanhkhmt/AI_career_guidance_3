from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field


FieldType = Literal["single_select", "scale_1_5", "text"]


class SurveyField(BaseModel):
    name: str
    label: str
    type: FieldType
    required: bool = True
    options: list[str] = Field(default_factory=list)
    description: str | None = None


class SurveySection(BaseModel):
    title: str
    description: str | None = None
    fields: list[SurveyField]


class SurveyTemplateRead(BaseModel):
    template_id: str
    feature_set_version: str
    model_version: str
    sections: list[SurveySection]


class SurveyResponseCreate(BaseModel):
    student_id: str
    template_id: str = "career_survey_v1"
    answers: dict[str, object]


class SurveyResponseRead(BaseModel):
    id: str
    student_id: str
    template_id: str
    answers: dict[str, object]
    normalized_features: dict[str, object]
    submitted_at: str
