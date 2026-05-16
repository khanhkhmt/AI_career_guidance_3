from django.urls import path

from .views import PredictionCreateView, PredictionDetailView, RecommendationCreateView

urlpatterns = [
    path("predictions", PredictionCreateView.as_view()),
    path("predictions/<str:prediction_id>", PredictionDetailView.as_view()),
    path("recommendations", RecommendationCreateView.as_view()),
]
