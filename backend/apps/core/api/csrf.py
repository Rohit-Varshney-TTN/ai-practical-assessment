"""CSRF token endpoint for browser clients using session authentication."""

from __future__ import annotations

from django.middleware.csrf import get_token
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import ensure_csrf_cookie
from apps.core.permissions import AllowUnauthenticatedAccess
from rest_framework.request import Request
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.core.api.responses import success_response


@method_decorator(ensure_csrf_cookie, name="dispatch")
class CSRFTokenView(APIView):
    """
    Return a CSRF token for cross-origin browser clients.

    Session-authenticated unsafe requests (POST, PATCH, etc.) must include the
    token in the ``X-CSRFToken`` header. This endpoint is unauthenticated so
    clients can obtain a token before or after establishing a session.
    """

    authentication_classes: list = []
    permission_classes = [AllowUnauthenticatedAccess]

    def get(self, request: Request) -> Response:
        return success_response({"csrfToken": get_token(request)})
