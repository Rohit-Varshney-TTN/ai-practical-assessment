"""Comment API permission classes."""

from __future__ import annotations

from typing import Any

from rest_framework.request import Request

from apps.comments.models import Comment
from apps.core.permissions import IsAuthenticatedAPIUser, is_active_authenticated_user


class CanAccessTicketComments(IsAuthenticatedAPIUser):
    """
    Comment endpoint permission for nested ticket comments (DD-02 flat model).

    Verifies access at the object level; parent ticket existence remains the
    view/selector responsibility (404), not a permission check.
    """

    def has_object_permission(self, request: Request, view: Any, obj: Comment) -> bool:
        return is_active_authenticated_user(request)
