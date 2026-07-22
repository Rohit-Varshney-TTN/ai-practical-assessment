from __future__ import annotations

from rest_framework import serializers

from apps.core.api.serializers.validators import validate_non_empty_text, validate_optional_non_empty_text
from apps.users.models import User


class UserReadSerializer(serializers.ModelSerializer):
    """Read representation matching the API ``UserSummary`` schema."""

    class Meta:
        model = User
        fields = ("id", "email", "first_name", "last_name")
        read_only_fields = fields


class UserCreateSerializer(serializers.ModelSerializer):
    """Validate user creation input."""

    password = serializers.CharField(write_only=True, min_length=8, max_length=128)

    class Meta:
        model = User
        fields = ("email", "password", "first_name", "last_name")

    def validate_email(self, value: str) -> str:
        normalized = value.strip().lower()
        if not normalized:
            raise serializers.ValidationError("This field may not be blank.")
        return normalized

    def validate_first_name(self, value: str) -> str:
        return validate_non_empty_text(value, field_name="first_name")

    def validate_last_name(self, value: str) -> str:
        return validate_non_empty_text(value, field_name="last_name")

    def validate(self, attrs: dict) -> dict:
        email = attrs["email"]
        if User.objects.filter(email=email).exists():
            raise serializers.ValidationError({"email": "A user with this email already exists."})
        return attrs

    def create(self, validated_data: dict) -> User:
        password = validated_data.pop("password")
        return User.objects.create_user(password=password, **validated_data)


class UserUpdateSerializer(serializers.ModelSerializer):
    """Validate partial user profile updates."""

    class Meta:
        model = User
        fields = ("first_name", "last_name")

    def validate_first_name(self, value: str | None) -> str | None:
        return validate_optional_non_empty_text(value, field_name="first_name")

    def validate_last_name(self, value: str | None) -> str | None:
        return validate_optional_non_empty_text(value, field_name="last_name")

    def validate(self, attrs: dict) -> dict:
        if not attrs:
            raise serializers.ValidationError("At least one field must be provided.")
        return attrs

    def update(self, instance: User, validated_data: dict) -> User:
        for field_name, value in validated_data.items():
            setattr(instance, field_name, value)
        instance.full_clean()
        instance.save()
        return instance
