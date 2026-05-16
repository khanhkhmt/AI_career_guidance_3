from __future__ import annotations

from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from .services import SurveyCatalogService


class ActiveSurveyTemplateView(APIView):
    def get(self, request: Request) -> Response:
        catalog = SurveyCatalogService()
        return Response(catalog.active_template())
