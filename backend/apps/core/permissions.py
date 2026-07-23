"""
Reusable DRF permission classes for the API.

Unauthenticated requests are rejected with **401** (handled by DRF before
``has_permission`` when no credentials are supplied). Authenticated but
inactive users, or users failing object-level checks, receive **403**
(``PERMISSION_DENIED`` via the global exception handler).
"""

from __future__ import annotations

from typing import Any

from rest_framework.permissions import BasePermission
from rest_framework.request import Request


def is_active_authenticated_user(request: Request) -> bool:
    user = request.user
    return bool(user and user.is_authenticated and user.is_active)


class AllowUnauthenticatedAccess(BasePermission):
    """Explicit opt-in for public endpoints (login, refresh, logout, health)."""

    def has_permission(self, request: Request, view: Any) -> bool:
        return True


class IsAuthenticatedAPIUser(BasePermission):
    """
    Require a valid, active authenticated user.

    Used as the project-wide default and as the base for resource-specific
    permission classes.
    """

    message = "Authentication credentials were not provided."

    def has_permission(self, request: Request, view: Any) -> bool:
        return is_active_authenticated_user(request)
