from __future__ import annotations

from fastapi import Depends, Header
from sqlalchemy import select
from sqlalchemy.orm import Session

from backend.app.core.errors import AppError
from backend.app.core.security import decode_access_token
from backend.app.db.session import get_db
from backend.app.models import User


def get_current_user(
    authorization: str | None = Header(default=None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise AppError("AUTH_REQUIRED", "Cần đăng nhập để sử dụng API.", 401)
    payload = decode_access_token(authorization.split(" ", 1)[1])
    user = db.scalar(select(User).where(User.id == payload["sub"], User.is_active.is_(True)))
    if user is None:
        raise AppError("AUTH_REQUIRED", "Tài khoản không tồn tại hoặc đã bị khóa.", 401)
    return user


def require_roles(*roles: str):
    def dependency(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise AppError("FORBIDDEN", "Bạn không có quyền thực hiện thao tác này.", 403)
        return current_user

    return dependency
