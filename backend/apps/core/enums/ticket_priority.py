from __future__ import annotations

from django.db import models


class TicketPriority(models.TextChoices):
    """Ticket urgency levels (data-model: ticket_priority)."""

    LOW = "low", "Low"
    MEDIUM = "medium", "Medium"
    HIGH = "high", "High"
    CRITICAL = "critical", "Critical"

    @classmethod
    def default(cls) -> TicketPriority:
        return cls.MEDIUM

    @property
    def sort_order(self) -> int:
        return _SORT_ORDER[self]


_SORT_ORDER: dict[TicketPriority, int] = {
    TicketPriority.LOW: 1,
    TicketPriority.MEDIUM: 2,
    TicketPriority.HIGH: 3,
    TicketPriority.CRITICAL: 4,
}
