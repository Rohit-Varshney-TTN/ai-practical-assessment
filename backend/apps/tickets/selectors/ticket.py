"""
Read-only ticket queries.

Selectors assemble optimized QuerySets for list, detail, search, and filter use
cases. Workflow and authorization rules belong in services, not here.
"""

from __future__ import annotations

from uuid import UUID

from django.db.models import Prefetch, Q, QuerySet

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
    queryset = Ticket.objects.select_related("created_by", "assigned_to")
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
    """Return all tickets for list endpoints (ordering applied by the API layer)."""
    return get_tickets_queryset()


def _normalize_search_query(query: str) -> str:
    return query.strip()


def apply_title_search(*, queryset: QuerySet[Ticket], query: str) -> QuerySet[Ticket]:
    """Filter tickets whose title contains the query string (case-insensitive)."""
    normalized_query = _normalize_search_query(query)
    if not normalized_query:
        return queryset.none()

    return queryset.filter(title__icontains=normalized_query)


def apply_description_search(*, queryset: QuerySet[Ticket], query: str) -> QuerySet[Ticket]:
    """Filter tickets whose description contains the query string (case-insensitive)."""
    normalized_query = _normalize_search_query(query)
    if not normalized_query:
        return queryset.none()

    return queryset.filter(description__icontains=normalized_query)


def apply_ticket_text_search(*, queryset: QuerySet[Ticket], query: str) -> QuerySet[Ticket]:
    """Filter tickets whose title or description contains the query string."""
    normalized_query = _normalize_search_query(query)
    if not normalized_query:
        return queryset.none()

    return queryset.filter(
        Q(title__icontains=normalized_query) | Q(description__icontains=normalized_query)
    )


def search_tickets_by_title(*, query: str) -> QuerySet[Ticket]:
    """Return tickets matching a title search."""
    return apply_title_search(queryset=list_tickets(), query=query)


def search_tickets_by_description(*, query: str) -> QuerySet[Ticket]:
    """Return tickets matching a description search."""
    return apply_description_search(queryset=list_tickets(), query=query)


def search_tickets(*, query: str) -> QuerySet[Ticket]:
    """
    Return tickets matching a title or description search.

    Matches FR-20 and description search at the database layer.
    """
    return apply_ticket_text_search(queryset=list_tickets(), query=query)


def filter_tickets_by_status(*, status: str | TicketStatus) -> QuerySet[Ticket]:
    """Return tickets in the given workflow status."""
    return list_tickets().filter(status=status)


def filter_tickets_by_priority(*, priority: str | TicketPriority) -> QuerySet[Ticket]:
    """Return tickets with the given priority."""
    return list_tickets().filter(priority=priority)


def filter_tickets_by_assignee(*, assignee_id: UUID | None) -> QuerySet[Ticket]:
    """
    Return tickets assigned to the given user.

    Pass ``assignee_id=None`` to return unassigned tickets only.
    """
    return list_tickets().filter(assigned_to_id=assignee_id)


def filter_tickets_by_creator(*, creator_id: UUID) -> QuerySet[Ticket]:
    """Return tickets created by the given user."""
    return list_tickets().filter(created_by_id=creator_id)


def find_ticket_ids_by_title_search(*, query: str, limit: int = 3) -> list[str]:
    """Return ticket UUID strings whose title/description match ``query`` (best-effort)."""
    normalized = query.strip()
    if len(normalized) < 3:
        return []
    matches = apply_ticket_text_search(queryset=list_tickets(), query=normalized).order_by(
        "-updated_at",
    )[:limit]
    return [str(ticket.id) for ticket in matches]
