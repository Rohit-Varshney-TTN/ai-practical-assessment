from __future__ import annotations

import logging
from typing import Any

from django.core.exceptions import PermissionDenied as DjangoPermissionDenied
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import (
    AuthenticationFailed,
    NotAuthenticated,
    NotFound,
    PermissionDenied,
    Throttled,
    ValidationError as DRFValidationError,
)
from rest_framework.views import exception_handler as drf_exception_handler
from rest_framework_simplejwt.exceptions import TokenError

from apps.core.api.responses import error_response
from apps.core.constants import REQUEST_ID_HEADER
from apps.core.exceptions import (
    ApplicationError,
    ErrorCode,
    ErrorDetail,
    error_details_from_mapping,
)

logger = logging.getLogger(__name__)


def _get_request_id(context: dict[str, Any]) -> str | None:
    request = context.get("request")
    if request is None:
        return None
    return getattr(request, "request_id", None)


def _validation_details(exc: DRFValidationError) -> list[ErrorDetail]:
    if isinstance(exc.detail, dict):
        return error_details_from_mapping(exc.detail)
    if isinstance(exc.detail, list):
        return [
            ErrorDetail(field="non_field_errors", message=str(message))
            for message in exc.detail
        ]
    return [ErrorDetail(field="non_field_errors", message=str(exc.detail))]


def custom_exception_handler(exc: Exception, context: dict[str, Any]):
    """
    Map exceptions to the standard API error envelope.

    See ``api-contract.md`` for response format and error codes.
    """
    request_id = _get_request_id(context)

    if isinstance(exc, ApplicationError):
        return error_response(
            code=exc.code,
            message=exc.message,
            status_code=exc.status_code,
            request_id=request_id,
            details=exc.details,
        )

    if isinstance(exc, DRFValidationError):
        return error_response(
            code=ErrorCode.VALIDATION_ERROR,
            message="Request validation failed.",
            status_code=status.HTTP_400_BAD_REQUEST,
            request_id=request_id,
            details=_validation_details(exc),
        )

    if isinstance(exc, NotAuthenticated):
        return error_response(
            code=ErrorCode.AUTHENTICATION_REQUIRED,
            message="Authentication credentials were not provided.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            request_id=request_id,
        )

    if isinstance(exc, AuthenticationFailed):
        request = context.get("request")
        path = getattr(request, "path", "") if request is not None else ""
        if path.rstrip("/").endswith("/login"):
            message = "Invalid email or password."
        else:
            message = "Token is invalid or expired."
        return error_response(
            code=ErrorCode.AUTHENTICATION_FAILED,
            message=message,
            status_code=status.HTTP_401_UNAUTHORIZED,
            request_id=request_id,
        )

    if isinstance(exc, (PermissionDenied, DjangoPermissionDenied)):
        return error_response(
            code=ErrorCode.PERMISSION_DENIED,
            message="You do not have permission to perform this action.",
            status_code=status.HTTP_403_FORBIDDEN,
            request_id=request_id,
        )

    if isinstance(exc, (NotFound, Http404)):
        return error_response(
            code=ErrorCode.NOT_FOUND,
            message="The requested resource was not found.",
            status_code=status.HTTP_404_NOT_FOUND,
            request_id=request_id,
        )

    if isinstance(exc, Throttled):
        headers = {}
        if exc.wait is not None:
            headers["Retry-After"] = str(int(exc.wait))
        return error_response(
            code=ErrorCode.RATE_LIMITED,
            message="Too many requests. Please try again later.",
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            request_id=request_id,
            headers=headers,
        )

    if isinstance(exc, TokenError):
        return error_response(
            code=ErrorCode.AUTHENTICATION_REQUIRED,
            message="Token is invalid or expired.",
            status_code=status.HTTP_401_UNAUTHORIZED,
            request_id=request_id,
        )

    response = drf_exception_handler(exc, context)
    if response is not None:
        # Derive the error code from the exception's own default code (e.g.
        # "method_not_allowed") rather than mislabelling every remaining DRF
        # error as VALIDATION_ERROR while keeping its real status code.
        default_code = getattr(exc, "default_code", None) or "error"
        detail = getattr(exc, "detail", None)
        message = str(detail) if detail is not None else "Request could not be processed."
        return error_response(
            code=str(default_code).upper(),
            message=message,
            status_code=response.status_code,
            request_id=request_id,
            details=[ErrorDetail(field="non_field_errors", message=message)],
        )

    logger.error(
        "unhandled_exception",
        extra={"request_id": request_id, "exc_type": type(exc).__name__},
        exc_info=True,
    )
    return error_response(
        code=ErrorCode.INTERNAL_ERROR,
        message="An internal server error occurred.",
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        request_id=request_id,
    )
