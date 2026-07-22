from __future__ import annotations

import re
from uuid import UUID

from django.core.exceptions import ValidationError as DjangoValidationError

from apps.core.exceptions import ErrorDetail, ValidationAppError


def normalize_whitespace(value: str) -> str:
    """Collapse internal whitespace and strip leading/trailing spaces."""
    return re.sub(r"\s+", " ", value).strip()


def ensure_non_empty_string(
    value: str | None,
    *,
    field_name: str,
) -> str:
    """Validate that a string is present and not blank after normalization."""
    if value is None:
        raise ValidationAppError(
            message="Request validation failed.",
            details=[ErrorDetail(field=field_name, message="This field is required.")],
        )

    normalized = normalize_whitespace(value)
    if not normalized:
        raise ValidationAppError(
            message="Request validation failed.",
            details=[ErrorDetail(field=field_name, message="This field may not be blank.")],
        )
    return normalized


def ensure_max_length(
    value: str,
    *,
    field_name: str,
    max_length: int,
) -> str:
    """Validate that a string does not exceed the allowed length."""
    if len(value) > max_length:
        raise ValidationAppError(
            message="Request validation failed.",
            details=[
                ErrorDetail(
                    field=field_name,
                    message=f"Ensure this field has no more than {max_length} characters.",
                )
            ],
        )
    return value


def parse_uuid(value: str, *, field_name: str = "id") -> UUID:
    """Parse a UUID string or raise a validation error."""
    try:
        return UUID(str(value))
    except (TypeError, ValueError) as exc:
        raise ValidationAppError(
            message="Request validation failed.",
            details=[ErrorDetail(field=field_name, message="Must be a valid UUID.")],
        ) from exc


def raise_django_validation_error(details: list[ErrorDetail]) -> None:
    """Raise Django's ``ValidationError`` from structured error details."""
    raise DjangoValidationError(
        {detail.field: detail.message for detail in details},
    )
