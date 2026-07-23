"""Serializers for authentication endpoints."""

from __future__ import annotations

from rest_framework import serializers
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.serializers import TokenRefreshSerializer as BaseTokenRefreshSerializer

from apps.core.api.serializers.validators import validate_non_empty_text
from apps.core.exceptions import AuthenticationRequiredError
from apps.users.services import authenticate_user, issue_token_pair


class LoginSerializer(serializers.Serializer):
    """Validate login credentials and authenticate the user."""

    email = serializers.EmailField()
    password = serializers.CharField(write_only=True, trim_whitespace=False)

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if not normalized:
            raise serializers.ValidationError("This field may not be blank.")
        return normalized

    def validate_password(self, value: str) -> str:
        return validate_non_empty_text(value, field_name="password")

    def validate(self, attrs: dict) -> dict:
        attrs["user"] = authenticate_user(
            email=attrs["email"],
            password=attrs["password"],
        )
        return attrs

    def create_tokens(self) -> dict[str, str]:
        return issue_token_pair(user=self.validated_data["user"])


class LogoutSerializer(serializers.Serializer):
    """Validate the refresh token submitted for logout."""

    refresh = serializers.CharField()

    def validate_refresh(self, value: str) -> str:
        return validate_non_empty_text(value, field_name="refresh")


class TokenRefreshSerializer(BaseTokenRefreshSerializer):
    """
    Exchange a valid refresh token for a new access token.

    Extends ``rest_framework_simplejwt`` rotation behaviour and maps invalid
    tokens to ``AuthenticationRequiredError`` (401) per ``api-contract.md``.
    """

    def validate_refresh(self, value: str) -> str:
        return validate_non_empty_text(value, field_name="refresh")

    def validate(self, attrs: dict) -> dict:
        try:
            return super().validate(attrs)
        except TokenError as exc:
            raise AuthenticationRequiredError(message="Token is invalid or expired.") from exc
