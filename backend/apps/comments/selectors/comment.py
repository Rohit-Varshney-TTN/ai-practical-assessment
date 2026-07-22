"""
Read-only comment queries.

Selectors load comment threads for tickets without applying business rules
about terminal ticket states (handled in services).
"""

from __future__ import annotations

from uuid import UUID

from django.db.models import QuerySet

from apps.comments.models import Comment


def get_comments_queryset() -> QuerySet[Comment]:
    """Base queryset for comment reads with author joined."""
    return Comment.objects.select_related("created_by").order_by("created_at")


def get_comments_for_ticket(*, ticket_id: UUID) -> QuerySet[Comment]:
    """
    Return all comments for a ticket in chronological order.

    Used by ticket detail views and comment list endpoints.
    """
    return get_comments_queryset().filter(ticket_id=ticket_id)
