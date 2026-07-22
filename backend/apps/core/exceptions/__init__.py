from apps.core.exceptions.base import (
    ApplicationError,
    AuthenticationFailedError,
    AuthenticationRequiredError,
    ConflictError,
    ErrorDetail,
    InternalServerError,
    NotFoundError,
    PermissionDeniedError,
    RateLimitedError,
    UnprocessableEntityError,
    ValidationAppError,
    error_details_from_mapping,
)
from apps.core.exceptions.codes import ErrorCode

__all__ = [
    "ApplicationError",
    "AuthenticationFailedError",
    "AuthenticationRequiredError",
    "ConflictError",
    "ErrorCode",
    "ErrorDetail",
    "InternalServerError",
    "NotFoundError",
    "PermissionDeniedError",
    "RateLimitedError",
    "UnprocessableEntityError",
    "ValidationAppError",
    "error_details_from_mapping",
]
