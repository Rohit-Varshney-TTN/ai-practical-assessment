"""Duplicate ticket detection for the authenticated creator."""

from __future__ import annotations

from uuid import UUID

from apps.tickets.selectors import apply_ticket_text_search, filter_tickets_by_creator, list_tickets
from apps.tickets.models import Ticket


def find_possible_duplicate_tickets(
    *,
    creator_id: UUID,
    title: str,
    limit: int = 5,
) -> list[Ticket]:
    """
    Return tickets created by the user that may match the proposed title.

    Used before ticket creation to avoid silent duplicates (KB triage policy).
    """
    queryset = filter_tickets_by_creator(creator_id=creator_id)
    queryset = apply_ticket_text_search(queryset=queryset, query=title)
    return list(queryset.order_by("-created_at")[:limit])