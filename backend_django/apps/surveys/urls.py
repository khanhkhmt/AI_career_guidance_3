from django.urls import path

from .views import ActiveSurveyTemplateView

urlpatterns = [
    path("survey-templates/active", ActiveSurveyTemplateView.as_view()),
]
