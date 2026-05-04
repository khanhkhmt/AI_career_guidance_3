from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user
from backend.app.db.session import get_db
from backend.app.models import SurveyResponse, User
from backend.app.schemas.survey import SurveyResponseCreate, SurveyResponseRead, SurveyTemplateRead
from backend.app.services.survey_catalog import SurveyCatalogService

router = APIRouter(tags=["survey"])


@router.get("/survey-templates/active", response_model=SurveyTemplateRead)
def active_template(_: User = Depends(get_current_user)) -> SurveyTemplateRead:
    return SurveyCatalogService().active_template()


@router.post("/students/{student_id}/survey-responses", response_model=SurveyResponseRead)
def create_survey_response(
    student_id: str,
    payload: SurveyResponseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> SurveyResponseRead:
    normalized = SurveyCatalogService().normalize_answers(payload.answers)
    survey = SurveyResponse(
        student_id=student_id,
        template_id=payload.template_id,
        answers=payload.answers,
        normalized_features=normalized,
        submitted_by=current_user.id,
    )
    db.add(survey)
    db.commit()
    db.refresh(survey)
    return SurveyResponseRead(
        id=survey.id,
        student_id=survey.student_id,
        template_id=survey.template_id,
        answers=survey.answers,
        normalized_features=survey.normalized_features,
        submitted_at=survey.submitted_at.isoformat(),
    )
