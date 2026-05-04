from __future__ import annotations

from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import Boolean, DateTime, Float, ForeignKey, String, Text
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
from sqlalchemy.types import JSON


def uuid_str() -> str:
    return str(uuid4())


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


class User(Base):
    __tablename__ = "users"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    password_hash: Mapped[str] = mapped_column(Text)
    full_name: Mapped[str] = mapped_column(String(255))
    role: Mapped[str] = mapped_column(String(32), default="student")
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow, onupdate=utcnow)

    students: Mapped[list[Student]] = relationship(back_populates="owner")


class Student(Base):
    __tablename__ = "students"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    user_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    student_code: Mapped[str | None] = mapped_column(String(64), unique=True, nullable=True)
    full_name: Mapped[str] = mapped_column(String(255))
    school_name: Mapped[str | None] = mapped_column(String(255), nullable=True)
    class_name: Mapped[str | None] = mapped_column(String(64), nullable=True)
    profile_data: Mapped[dict] = mapped_column(JSON, default=dict)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    owner: Mapped[User | None] = relationship(back_populates="students")
    survey_responses: Mapped[list[SurveyResponse]] = relationship(back_populates="student")
    prediction_results: Mapped[list[PredictionResult]] = relationship(back_populates="student")


class ModelVersion(Base):
    __tablename__ = "model_versions"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    version: Mapped[str] = mapped_column(String(128), unique=True, index=True)
    feature_set_version: Mapped[str] = mapped_column(String(128))
    data_version: Mapped[str] = mapped_column(String(128), default="data_nckh_ver2")
    artifact_uri: Mapped[str] = mapped_column(Text)
    label_mapping: Mapped[dict] = mapped_column(JSON, default=dict)
    metrics: Mapped[dict] = mapped_column(JSON, default=dict)
    config: Mapped[dict] = mapped_column(JSON, default=dict)
    global_explanation: Mapped[dict] = mapped_column(JSON, default=dict)
    is_active: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    predictions: Mapped[list[PredictionResult]] = relationship(back_populates="model_version")


class SurveyResponse(Base):
    __tablename__ = "survey_responses"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("students.id"), index=True)
    template_id: Mapped[str] = mapped_column(String(128), default="career_survey_v1")
    answers: Mapped[dict] = mapped_column(JSON)
    normalized_features: Mapped[dict] = mapped_column(JSON, default=dict)
    submitted_by: Mapped[str | None] = mapped_column(String(36), ForeignKey("users.id"), nullable=True)
    submitted_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    student: Mapped[Student] = relationship(back_populates="survey_responses")
    predictions: Mapped[list[PredictionResult]] = relationship(back_populates="survey_response")


class PredictionResult(Base):
    __tablename__ = "prediction_results"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    student_id: Mapped[str] = mapped_column(String(36), ForeignKey("students.id"), index=True)
    survey_response_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("survey_responses.id"), nullable=True)
    model_version_id: Mapped[str] = mapped_column(String(36), ForeignKey("model_versions.id"))
    predicted_label: Mapped[str] = mapped_column(String(128))
    predicted_label_vi: Mapped[str] = mapped_column(String(255))
    confidence: Mapped[float] = mapped_column(Float)
    probabilities: Mapped[list] = mapped_column(JSON)
    warning_flags: Mapped[list] = mapped_column(JSON, default=list)
    input_snapshot: Mapped[dict] = mapped_column(JSON)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    student: Mapped[Student] = relationship(back_populates="prediction_results")
    survey_response: Mapped[SurveyResponse | None] = relationship(back_populates="predictions")
    model_version: Mapped[ModelVersion] = relationship(back_populates="predictions")
    explanation: Mapped[XAIExplanation | None] = relationship(back_populates="prediction", uselist=False)


class XAIExplanation(Base):
    __tablename__ = "xai_explanations"

    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=uuid_str)
    prediction_result_id: Mapped[str] = mapped_column(String(36), ForeignKey("prediction_results.id"), unique=True)
    method: Mapped[str] = mapped_column(String(64), default="feature_importance_proxy")
    local_explanation: Mapped[dict] = mapped_column(JSON)
    raw_values: Mapped[dict | None] = mapped_column(JSON, nullable=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=utcnow)

    prediction: Mapped[PredictionResult] = relationship(back_populates="explanation")
