from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from apps.core.exceptions.codes import ErrorCode


@dataclass
class ErrorDetail:
    field: str
    message: str

    def to_dict(self) -> dict[str, str]:
        return {"field": self.field, "message": self.message}


class ApplicationError(Exception):
    """Base class for domain and infrastructure errors mapped to API responses."""

    default_code: str = ErrorCode.INTERNAL_ERROR
    default_message: str = "An unexpected error occurred."
    status_code: int = 500

    def __init__(
        self,
        *,
        message: str | None = None,
        code: str | None = None,
        details: list[ErrorDetail] | None = None,
        status_code: int | None = None,
    ) -> None:
        self.message = message or self.default_message
        self.code = code or self.default_code
        self.details = details or []
        self.status_code = status_code or self.status_code
        super().__init__(self.message)


class ValidationAppError(ApplicationError):
    default_code = ErrorCode.VALIDATION_ERROR
    default_message = "Request validation failed."
    status_code = 400


class AuthenticationRequiredError(ApplicationError):
    default_code = ErrorCode.AUTHENTICATION_REQUIRED
    default_message = "Authentication credentials were not provided."
    status_code = 401


class AuthenticationFailedError(ApplicationError):
    default_code = ErrorCode.AUTHENTICATION_FAILED
    default_message = "Invalid authentication credentials."
    status_code = 401


class PermissionDeniedError(ApplicationError):
    default_code = ErrorCode.PERMISSION_DENIED
    default_message = "You do not have permission to perform this action."
    status_code = 403


class NotFoundError(ApplicationError):
    default_code = ErrorCode.NOT_FOUND
    default_message = "The requested resource was not found."
    status_code = 404


class ConflictError(ApplicationError):
    default_code = ErrorCode.CONFLICT
    default_message = "The request conflicts with the current state of the resource."
    status_code = 409


class UnprocessableEntityError(ApplicationError):
    default_code = ErrorCode.UNPROCESSABLE_ENTITY
    default_message = "The request could not be processed."
    status_code = 422


class RateLimitedError(ApplicationError):
    default_code = ErrorCode.RATE_LIMITED
    default_message = "Too many requests. Please try again later."
    status_code = 429


class InternalServerError(ApplicationError):
    default_code = ErrorCode.INTERNAL_ERROR
    default_message = "An internal server error occurred."
    status_code = 500


def error_details_from_mapping(
    errors: dict[str, Any],
    *,
    default_field: str = "non_field_errors",
) -> list[ErrorDetail]:
    """Convert a field-to-messages mapping into ``ErrorDetail`` objects."""
    details: list[ErrorDetail] = []

    for field_name, messages in errors.items():
        field_key = default_field if field_name in {"non_field_errors", "__all__"} else field_name
        normalized_messages = messages if isinstance(messages, list) else [messages]
        for message in normalized_messages:
            if isinstance(message, dict):
                details.extend(error_details_from_mapping(message, default_field=field_key))
            else:
                details.append(ErrorDetail(field=field_key, message=str(message)))

    return details
