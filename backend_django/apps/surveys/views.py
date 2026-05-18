from __future__ import annotations

from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from common.i18n import resolve_language

from .services import SurveyCatalogService


class ActiveSurveyTemplateView(APIView):
    def get(self, request: Request) -> Response:
        language = resolve_language(request)
        catalog = SurveyCatalogService()
        return Response(catalog.active_template(language=language))
