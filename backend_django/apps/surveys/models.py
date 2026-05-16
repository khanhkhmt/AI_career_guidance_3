from __future__ import annotations

import uuid

from django.conf import settings
from django.db import models


class SurveyResponse(models.Model):
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    student = models.ForeignKey(
        "students.Student",
        on_delete=models.CASCADE,
        related_name="survey_responses",
    )
    template_id = models.CharField(max_length=128, default="career_survey_v1")
    answers = models.JSONField()
    normalized_features = models.JSONField(default=dict)
    submitted_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
    )
    submitted_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        db_table = "survey_responses"

    def __str__(self) -> str:
        return f"SurveyResponse {self.id} — student {self.student_id}"
