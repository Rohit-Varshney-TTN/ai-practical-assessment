"""
Ticket workflow transition rules (BR-05, BR-06).

Transition validation is enforced exclusively in the service layer.
"""

from __future__ import annotations

from apps.core.enums import TicketStatus
from apps.tickets.exceptions import InvalidStatusTransitionError

ALLOWED_TRANSITIONS: dict[TicketStatus, frozenset[TicketStatus]] = {
    TicketStatus.OPEN: frozenset({TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED}),
    TicketStatus.IN_PROGRESS: frozenset({TicketStatus.RESOLVED, TicketStatus.CANCELLED}),
    TicketStatus.RESOLVED: frozenset({TicketStatus.CLOSED}),
    TicketStatus.CLOSED: frozenset(),
    TicketStatus.CANCELLED: frozenset(),
}


def validate_status_transition(*, from_status: str | TicketStatus, to_status: str | TicketStatus) -> None:
    """
    Validate a requested status transition against the workflow matrix.

    Raises ``InvalidStatusTransitionError`` when the transition is not allowed.
    """
    current = TicketStatus(from_status)
    target = TicketStatus(to_status)

    if current == target:
        return

    allowed_targets = ALLOWED_TRANSITIONS.get(current, frozenset())
    if target not in allowed_targets:
        raise InvalidStatusTransitionError(from_status=current.value, to_status=target.value)
