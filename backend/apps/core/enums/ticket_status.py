from __future__ import annotations

from django.db import models


class TicketStatus(models.TextChoices):
    """Ticket workflow states (data-model: ticket_status)."""

    OPEN = "open", "Open"
    IN_PROGRESS = "in_progress", "In Progress"
    RESOLVED = "resolved", "Resolved"
    CLOSED = "closed", "Closed"
    CANCELLED = "cancelled", "Cancelled"

    @classmethod
    def default(cls) -> TicketStatus:
        return cls.OPEN

    @property
    def is_terminal(self) -> bool:
        return self in _TERMINAL_STATUSES


_TERMINAL_STATUSES = frozenset({TicketStatus.CLOSED, TicketStatus.CANCELLED})
