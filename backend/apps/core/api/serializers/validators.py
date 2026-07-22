from __future__ import annotations

from rest_framework import serializers

from apps.core.utils.validation import normalize_whitespace


def validate_non_empty_text(value: str, *, field_name: str) -> str:
    """Normalize and ensure a required text field is not blank."""
    normalized = normalize_whitespace(value)
    if not normalized:
        raise serializers.ValidationError("This field may not be blank.")
    return normalized


def validate_optional_non_empty_text(value: str | None, *, field_name: str) -> str | None:
    """Normalize an optional text field and reject blank values when provided."""
    if value is None:
        return None

    normalized = normalize_whitespace(value)
    if not normalized:
        raise serializers.ValidationError("This field may not be blank.")
    return normalized
