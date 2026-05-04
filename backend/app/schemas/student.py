from __future__ import annotations

from pydantic import BaseModel


class StudentCreate(BaseModel):
    full_name: str
    student_code: str | None = None
    school_name: str | None = None
    class_name: str | None = None
    profile_data: dict[str, object] = {}


class StudentRead(BaseModel):
    id: str
    student_code: str | None = None
    full_name: str
    school_name: str | None = None
    class_name: str | None = None
    profile_data: dict[str, object]
