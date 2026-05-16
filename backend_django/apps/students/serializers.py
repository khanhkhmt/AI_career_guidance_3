from __future__ import annotations

from rest_framework import serializers

from .models import Student


class StudentSerializer(serializers.ModelSerializer):
    id = serializers.UUIDField(read_only=True)

    class Meta:
        model = Student
        fields = ["id", "student_code", "full_name", "school_name", "class_name", "profile_data"]


class StudentCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Student
        fields = ["full_name", "student_code", "school_name", "class_name", "profile_data"]
        extra_kwargs = {
            "student_code": {"required": False, "allow_null": True},
            "school_name": {"required": False, "allow_null": True},
            "class_name": {"required": False, "allow_null": True},
            "profile_data": {"required": False},
        }
