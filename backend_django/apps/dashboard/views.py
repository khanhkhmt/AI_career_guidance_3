from __future__ import annotations

from django.db.models import Avg, Count
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsCounselorOrAdmin
from apps.predictions.models import ModelVersion, PredictionResult
from apps.students.models import Student


# Stable bucket codes — frontend i18n maps these to localized labels.
# Legacy ``label`` field stays as Phase-1 VI string for backwards compatibility.
_CONFIDENCE_BUCKET_LABELS = {
    "high": "Cao",
    "medium": "Trung binh",
    "low": "Thap",
}
_WARNING_BUCKET_LABELS = {
    "needs_review": "Can xem lai",
    "stable": "On dinh",
}


class ModelVersionListView(APIView):
    permission_classes = [IsCounselorOrAdmin]

    def get(self, request: Request) -> Response:
        versions = ModelVersion.objects.order_by("-created_at")
        data = [
            {
                "id": str(v.id),
                "version": v.version,
                "feature_set_version": v.feature_set_version,
                "artifact_uri": v.artifact_uri,
                "metrics": v.metrics,
                "config": v.config,
                "is_active": v.is_active,
            }
            for v in versions
        ]
        return Response(data)


class StatisticsView(APIView):
    permission_classes = [IsCounselorOrAdmin]

    def get(self, request: Request) -> Response:
        total_students = Student.objects.count()
        total_predictions = PredictionResult.objects.count()
        avg_conf = PredictionResult.objects.aggregate(avg=Avg("confidence"))["avg"] or 0.0

        label_distribution = list(
            PredictionResult.objects.values("predicted_label_vi")
            .annotate(count=Count("id"))
            .order_by("-count")
            .values_list("predicted_label_vi", "count")
        )

        all_confidences = list(PredictionResult.objects.values_list("confidence", flat=True))
        buckets = {"high": 0, "medium": 0, "low": 0}
        for c in all_confidences:
            if c >= 0.75:
                buckets["high"] += 1
            elif c >= 0.55:
                buckets["medium"] += 1
            else:
                buckets["low"] += 1

        all_flags = list(PredictionResult.objects.values_list("warning_flags", flat=True))
        warning_count = sum(1 for flags in all_flags if flags)
        clear_count = max(total_predictions - warning_count, 0)

        return Response({
            "total_students": total_students,
            "total_predictions": total_predictions,
            "average_confidence": round(avg_conf, 4),
            "low_confidence_count": buckets["low"],
            "warning_count": warning_count,
            "label_distribution": [
                {"label": label or "Chua co nhan", "count": int(count)}
                for label, count in label_distribution
            ],
            "confidence_buckets": [
                {"bucket": code, "label": _CONFIDENCE_BUCKET_LABELS[code], "count": count}
                for code, count in buckets.items()
            ],
            "warning_distribution": [
                {"bucket": "needs_review", "label": _WARNING_BUCKET_LABELS["needs_review"], "count": warning_count},
                {"bucket": "stable", "label": _WARNING_BUCKET_LABELS["stable"], "count": clear_count},
            ],
        })
