"""Health check endpoints (liveness and readiness).

These are intentionally unauthenticated so container orchestrators and the
Docker ``HEALTHCHECK`` can probe the service. See ``api-contract.md`` §1–2.
"""

from __future__ import annotations

import logging

from django.db import connection
from rest_framework import status
from apps.core.permissions import AllowUnauthenticatedAccess
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.api.responses import error_response
from apps.core.exceptions import ErrorCode

logger = logging.getLogger(__name__)


class LivenessView(APIView):
    """Confirm the API process is running (no dependencies checked)."""

    authentication_classes: list = []
    permission_classes = [AllowUnauthenticatedAccess]

    def get(self, request: Request) -> Response:
        return Response({"status": "ok"})


class ReadinessView(APIView):
    """Confirm the API can serve traffic, including database connectivity."""

    authentication_classes: list = []
    permission_classes = [AllowUnauthenticatedAccess]

    def get(self, request: Request) -> Response:
        try:
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1")
                cursor.fetchone()
        except Exception:
            logger.warning(
                "readiness_check_failed",
                extra={"request_id": getattr(request, "request_id", None)},
                exc_info=True,
            )
            return error_response(
                code=ErrorCode.INTERNAL_ERROR,
                message="Database is not reachable.",
                status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
                request_id=getattr(request, "request_id", None),
            )

        return Response({"status": "ok", "database": "ok"})
