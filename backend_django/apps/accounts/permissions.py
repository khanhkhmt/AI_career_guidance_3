from __future__ import annotations

from rest_framework.permissions import BasePermission
from rest_framework.request import Request
from rest_framework.views import APIView


class IsCounselorOrAdmin(BasePermission):
    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(
            request.user
            and request.user.is_authenticated
            and request.user.role in ("counselor", "admin")
        )


class IsStudentOwnerOrStaff(BasePermission):
    """Allows access if the user is staff (admin/counselor) or owns the student resource."""

    def has_permission(self, request: Request, view: APIView) -> bool:
        return bool(request.user and request.user.is_authenticated)

    def has_object_permission(self, request: Request, view: APIView, obj) -> bool:
        if request.user.role in ("admin", "counselor"):
            return True
        from apps.students.models import Student

        if isinstance(obj, Student):
            return obj.user_id == request.user.id
        # For PredictionResult, check via student
        if hasattr(obj, "student"):
            return obj.student.user_id == request.user.id
        return False
