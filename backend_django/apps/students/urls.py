from django.urls import path

from .views import StudentDetailView, StudentListCreateView, StudentPredictionsView

urlpatterns = [
    path("students", StudentListCreateView.as_view()),
    path("students/<str:student_id>", StudentDetailView.as_view()),
    path("students/<str:student_id>/predictions", StudentPredictionsView.as_view()),
]
