from __future__ import annotations

from typing import Any

from rest_framework.response import Response

from apps.core.constants import REQUEST_ID_HEADER
from apps.core.exceptions import ErrorDetail


def build_error_payload(
    *,
    code: str,
    message: str,
    request_id: str | None,
    details: list[ErrorDetail] | None = None,
) -> dict[str, Any]:
    """Build the standard API error envelope."""
    return {
        "error": {
            "code": code,
            "message": message,
            "details": [detail.to_dict() for detail in (details or [])],
            "request_id": request_id,
        }
    }


def error_response(
    *,
    code: str,
    message: str,
    status_code: int,
    request_id: str | None = None,
    details: list[ErrorDetail] | None = None,
    headers: dict[str, str] | None = None,
) -> Response:
    """Return a DRF response using the standard error envelope."""
    response_headers = dict(headers or {})
    if request_id:
        response_headers[REQUEST_ID_HEADER] = request_id

    return Response(
        build_error_payload(
            code=code,
            message=message,
            request_id=request_id,
            details=details,
        ),
        status=status_code,
        headers=response_headers,
    )


def success_response(
    data: Any,
    *,
    status_code: int = 200,
    headers: dict[str, str] | None = None,
) -> Response:
    """Return a successful API response with a resource or payload body."""
    return Response(data, status=status_code, headers=headers or {})


def created_response(
    data: Any,
    *,
    headers: dict[str, str] | None = None,
) -> Response:
    """Return HTTP 201 with a created resource body."""
    return success_response(data, status_code=201, headers=headers)


def no_content_response(*, headers: dict[str, str] | None = None) -> Response:
    """Return HTTP 204 with an empty body."""
    return Response(status=204, headers=headers or {})
