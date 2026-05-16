from django.urls import path

from .views import ModelVersionListView, StatisticsView

urlpatterns = [
    path("admin/model-versions", ModelVersionListView.as_view()),
    path("admin/statistics", StatisticsView.as_view()),
]
