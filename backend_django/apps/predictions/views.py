from __future__ import annotations

from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.recommendations.services import RecommendationService
from common.exceptions import AppError

from .services import PredictionService


class PredictionCreateView(APIView):
    def post(self, request: Request) -> Response:
        features = request.data.get("features")
        feature_set_version = request.data.get("feature_set_version", "")
        if not features or not isinstance(features, dict):
            raise AppError("VALIDATION_ERROR", "features phải là một object hợp lệ.", 422, {})
        result = PredictionService(request.user).create(features, feature_set_version)
        return Response(result, status=201)


class PredictionDetailView(APIView):
    def get(self, request: Request, prediction_id: str) -> Response:
        result = PredictionService(request.user).get(prediction_id)
        return Response(result)


class RecommendationCreateView(APIView):
    def post(self, request: Request) -> Response:
        prediction_id = request.data.get("prediction_id")
        if not prediction_id:
            raise AppError("VALIDATION_ERROR", "prediction_id là bắt buộc.", 422, {})
        prediction = PredictionService(request.user).get(str(prediction_id))
        recommendation, payload = RecommendationService().build(prediction)
        return Response(
            {
                "prediction_id": prediction_id,
                "recommendation": recommendation,
                "recommendation_payload": payload,
            }
        )
