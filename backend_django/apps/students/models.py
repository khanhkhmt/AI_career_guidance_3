from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models


class Student(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name="students",
    )
    student_code = models.CharField(max_length=64, unique=True, null=True, blank=True)
    full_name = models.CharField(max_length=255)
    school_name = models.CharField(max_length=255, null=True, blank=True)
    class_name = models.CharField(max_length=64, null=True, blank=True)
    profile_data = models.JSONField(default=dict)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "students"

    def __str__(self) -> str:
        return f"{self.full_name} ({self.student_code or 'no-code'})"
