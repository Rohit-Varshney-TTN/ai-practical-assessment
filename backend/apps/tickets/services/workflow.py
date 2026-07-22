"""
Ticket status state machine (BR-05, BR-06).

Transition validation is enforced exclusively in the service layer and is
independent of HTTP/API concerns.
"""

from __future__ import annotations

from typing import ClassVar

from apps.core.enums import TicketStatus
from apps.tickets.exceptions import InvalidStatusTransitionError

ALLOWED_TRANSITIONS: dict[TicketStatus, frozenset[TicketStatus]] = {
    TicketStatus.OPEN: frozenset({TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED}),
    TicketStatus.IN_PROGRESS: frozenset({TicketStatus.RESOLVED, TicketStatus.CANCELLED}),
    TicketStatus.RESOLVED: frozenset({TicketStatus.CLOSED}),
    TicketStatus.CLOSED: frozenset(),
    TicketStatus.CANCELLED: frozenset(),
}


class TicketStatusStateMachine:
    """
    Reusable ticket workflow state machine.

    Encapsulates the allowed transition matrix and exposes helpers for
    querying and validating status changes without coupling to persistence.
    """

    ALLOWED_TRANSITIONS: ClassVar[dict[TicketStatus, frozenset[TicketStatus]]] = ALLOWED_TRANSITIONS

    @staticmethod
    def normalize_status(status: str | TicketStatus) -> TicketStatus:
        """Coerce a raw or enum status value to ``TicketStatus``."""
        return TicketStatus(status)

    def get_allowed_targets(self, from_status: str | TicketStatus) -> frozenset[TicketStatus]:
        """Return statuses that may be reached from ``from_status``."""
        current = self.normalize_status(from_status)
        return self.ALLOWED_TRANSITIONS.get(current, frozenset())

    def can_transition(
        self,
        *,
        from_status: str | TicketStatus,
        to_status: str | TicketStatus,
    ) -> bool:
        """Return whether ``to_status`` is permitted from ``from_status``."""
        current = self.normalize_status(from_status)
        target = self.normalize_status(to_status)

        if current == target:
            return True

        return target in self.get_allowed_targets(current)

    def validate_transition(
        self,
        *,
        from_status: str | TicketStatus,
        to_status: str | TicketStatus,
    ) -> None:
        """
        Validate a requested status transition against the workflow matrix.

        Raises ``InvalidStatusTransitionError`` when the transition is not allowed.
        """
        current = self.normalize_status(from_status)
        target = self.normalize_status(to_status)

        if current == target:
            return

        allowed_targets = self.get_allowed_targets(current)
        if target not in allowed_targets:
            raise InvalidStatusTransitionError(
                from_status=current.value,
                to_status=target.value,
                allowed_targets=tuple(sorted(status.value for status in allowed_targets)),
            )


ticket_status_state_machine = TicketStatusStateMachine()


def validate_status_transition(*, from_status: str | TicketStatus, to_status: str | TicketStatus) -> None:
    """Validate a status transition using the shared state machine instance."""
    ticket_status_state_machine.validate_transition(from_status=from_status, to_status=to_status)
