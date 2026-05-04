from __future__ import annotations

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.api.deps import get_current_user, require_roles
from backend.app.core.errors import AppError
from backend.app.db.session import get_db
from backend.app.models import PredictionResult, Student, User
from backend.app.schemas.prediction import PredictionRead
from backend.app.schemas.student import StudentCreate, StudentRead
from backend.app.services.prediction_service import PredictionService

router = APIRouter(prefix="/students", tags=["students"])


@router.post("", response_model=StudentRead)
def create_student(
    payload: StudentCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentRead:
    owner_id = current_user.id if current_user.role == "student" else None
    student = Student(
        user_id=owner_id,
        student_code=payload.student_code,
        full_name=payload.full_name,
        school_name=payload.school_name,
        class_name=payload.class_name,
        profile_data=payload.profile_data,
    )
    db.add(student)
    db.commit()
    db.refresh(student)
    return _student_read(student)


@router.get("", response_model=list[StudentRead])
def list_students(
    current_user: User = Depends(require_roles("admin", "counselor")),
    db: Session = Depends(get_db),
) -> list[StudentRead]:
    _ = current_user
    return [_student_read(student) for student in db.scalars(select(Student)).all()]


@router.get("/{student_id}", response_model=StudentRead)
def get_student(
    student_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> StudentRead:
    student = db.get(Student, student_id)
    if student is None:
        raise AppError("NOT_FOUND", "Không tìm thấy học sinh.", 404)
    if current_user.role == "student" and student.user_id != current_user.id:
        raise AppError("FORBIDDEN", "Bạn chỉ được xem hồ sơ của mình.", 403)
    return _student_read(student)


@router.get("/{student_id}/predictions", response_model=list[PredictionRead])
def student_predictions(
    student_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[PredictionRead]:
    service = PredictionService(db)
    predictions = db.scalars(
        select(PredictionResult)
        .where(PredictionResult.student_id == student_id)
        .order_by(PredictionResult.created_at.desc())
    ).all()
    return [service.get_prediction(prediction.id, current_user) for prediction in predictions]


def _student_read(student: Student) -> StudentRead:
    return StudentRead(
        id=student.id,
        student_code=student.student_code,
        full_name=student.full_name,
        school_name=student.school_name,
        class_name=student.class_name,
        profile_data=student.profile_data,
    )
