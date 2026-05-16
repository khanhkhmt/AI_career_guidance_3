from __future__ import annotations

from django.contrib.auth import authenticate
from rest_framework import serializers
from rest_framework_simplejwt.tokens import RefreshToken

from .models import User


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ["id", "email", "full_name", "role"]


class CustomTokenObtainPairSerializer(serializers.Serializer):
    email = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs: dict) -> dict:
        email = attrs["email"]
        password = attrs["password"]
        user = authenticate(
            request=self.context.get("request"),
            username=email,
            password=password,
        )
        if not user or not user.is_active:
            raise serializers.ValidationError("Email hoặc mật khẩu không đúng.")

        refresh = RefreshToken.for_user(user)
        # Embed role into the access token payload
        refresh.access_token["role"] = user.role

        return {
            "access_token": str(refresh.access_token),
            "token_type": "bearer",
            "user": UserSerializer(user).data,
        }
