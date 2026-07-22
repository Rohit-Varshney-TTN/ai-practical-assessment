"""
Read-only user queries.

Selectors return QuerySets or single records for use by services and API views.
They must not perform writes or encode HTTP/business rules.
"""

from __future__ import annotations

from uuid import UUID

from django.db.models import QuerySet

from apps.users.models import User


def get_users_queryset(*, active_only: bool = True) -> QuerySet[User]:
    """Base queryset for user reads ordered by email."""
    queryset = User.objects.all().order_by("email")
    if active_only:
        queryset = queryset.filter(is_active=True)
    return queryset


def get_user_by_id(*, user_id: UUID, active_only: bool = False) -> User | None:
    """
    Return a single user by primary key.

    Returns ``None`` when no matching user exists. Set ``active_only=True`` to
    exclude deactivated accounts (for example assignment dropdowns).
    """
    return get_users_queryset(active_only=active_only).filter(pk=user_id).first()


def list_users(*, active_only: bool = True) -> QuerySet[User]:
    """
    Return all users for listing and assignment pickers.

    Defaults to active users only.
    """
    return get_users_queryset(active_only=active_only)
