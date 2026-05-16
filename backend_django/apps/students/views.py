from __future__ import annotations

from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.accounts.permissions import IsCounselorOrAdmin, IsStudentOwnerOrStaff
from common.exceptions import AppError

from .models import Student
from .serializers import StudentCreateSerializer, StudentSerializer


class StudentListCreateView(APIView):
    def get_permissions(self):
        if self.request.method == "GET":
            return [IsCounselorOrAdmin()]
        return [IsStudentOwnerOrStaff()]

    def get(self, request: Request) -> Response:
        students = Student.objects.all().order_by("-created_at")
        return Response(StudentSerializer(students, many=True).data)

    def post(self, request: Request) -> Response:
        serializer = StudentCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        student = serializer.save(user=request.user)
        return Response(StudentSerializer(student).data, status=201)


class StudentDetailView(APIView):
    permission_classes = [IsStudentOwnerOrStaff]

    def _get_student(self, student_id: str) -> Student:
        try:
            return Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            raise AppError("NOT_FOUND", "Không tìm thấy học sinh.", 404)

    def get(self, request: Request, student_id: str) -> Response:
        student = self._get_student(student_id)
        self.check_object_permissions(request, student)
        return Response(StudentSerializer(student).data)


class StudentPredictionsView(APIView):
    permission_classes = [IsStudentOwnerOrStaff]

    def get(self, request: Request, student_id: str) -> Response:
        try:
            student = Student.objects.get(id=student_id)
        except Student.DoesNotExist:
            raise AppError("NOT_FOUND", "Không tìm thấy học sinh.", 404)
        self.check_object_permissions(request, student)

        from apps.predictions.models import PredictionResult
        from apps.predictions.serializers import PredictionReadSerializer

        predictions = (
            PredictionResult.objects.filter(student=student)
            .select_related("model_version", "survey_response")
            .prefetch_related("explanation")
            .order_by("-created_at")
        )
        return Response(PredictionReadSerializer(predictions, many=True).data)
