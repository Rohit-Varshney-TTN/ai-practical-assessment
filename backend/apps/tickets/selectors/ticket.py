"""
Read-only ticket queries.

Selectors assemble optimized QuerySets for list, detail, search, and filter use
cases. Workflow and authorization rules belong in services, not here.
"""

from __future__ import annotations

from uuid import UUID

from django.db.models import Prefetch, QuerySet

from apps.comments.models import Comment
from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.models import Ticket


def _comments_prefetch() -> Prefetch:
    return Prefetch(
        "comments",
        queryset=Comment.objects.select_related("created_by").order_by("created_at"),
    )


def get_tickets_queryset(*, prefetch_comments: bool = False) -> QuerySet[Ticket]:
    """
    Base queryset for ticket reads with creator and assignee joined.

    Enable ``prefetch_comments`` for detail views that render comment threads.
    """
    queryset = Ticket.objects.select_related("created_by", "assigned_to").order_by("-created_at")
    if prefetch_comments:
        queryset = queryset.prefetch_related(_comments_prefetch())
    return queryset


def get_ticket_by_id(*, ticket_id: UUID, prefetch_comments: bool = True) -> Ticket | None:
    """
    Return a single ticket by primary key.

    Returns ``None`` when no matching ticket exists. Comments are prefetched by
    default to support ticket detail screens without N+1 queries.
    """
    return (
        get_tickets_queryset(prefetch_comments=prefetch_comments)
        .filter(pk=ticket_id)
        .first()
    )


def list_tickets() -> QuerySet[Ticket]:
    """Return all tickets ordered newest first (paginated by the API layer)."""
    return get_tickets_queryset()


def search_tickets(*, query: str) -> QuerySet[Ticket]:
    """
    Return tickets whose title contains the query string (case-insensitive).

    Matches FR-20 / DD-08 title search behavior at the database layer.
    """
    normalized_query = query.strip()
    if not normalized_query:
        return get_tickets_queryset().none()

    return get_tickets_queryset().filter(title__icontains=normalized_query)


def filter_tickets_by_status(*, status: str | TicketStatus) -> QuerySet[Ticket]:
    """Return tickets in the given workflow status."""
    return get_tickets_queryset().filter(status=status)


def filter_tickets_by_priority(*, priority: str | TicketPriority) -> QuerySet[Ticket]:
    """Return tickets with the given priority."""
    return get_tickets_queryset().filter(priority=priority)


def filter_tickets_by_assignee(*, assignee_id: UUID | None) -> QuerySet[Ticket]:
    """
    Return tickets assigned to the given user.

    Pass ``assignee_id=None`` to return unassigned tickets only.
    """
    return get_tickets_queryset().filter(assigned_to_id=assignee_id)
