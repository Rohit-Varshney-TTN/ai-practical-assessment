"""Ticket API permission classes."""

from __future__ import annotations

from typing import Any

from rest_framework.request import Request

from apps.core.permissions import IsAuthenticatedAPIUser, is_active_authenticated_user
from apps.tickets.models import Ticket


class CanAccessTicket(IsAuthenticatedAPIUser):
    """
    Ticket endpoint permission (DD-02 flat model).

    Any active authenticated user may access tickets. Object-level hook is
    provided for future role-based rules without changing view code.
    """

    def has_object_permission(self, request: Request, view: Any, obj: Ticket) -> bool:
        return is_active_authenticated_user(request)
