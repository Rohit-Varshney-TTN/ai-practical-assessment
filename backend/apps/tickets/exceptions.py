"""Domain exceptions for the tickets app."""

from __future__ import annotations

from uuid import UUID

from apps.core.exceptions import ErrorCode, ErrorDetail, NotFoundError, UnprocessableEntityError


class TicketNotFoundError(NotFoundError):
    """Raised when a ticket cannot be loaded by primary key."""

    def __init__(self, *, ticket_id: UUID) -> None:
        super().__init__(message="The requested ticket was not found.")
        self.ticket_id = ticket_id


class TicketNotEditableError(UnprocessableEntityError):
    """Raised when a field edit is attempted on a terminal-state ticket."""

    default_code = ErrorCode.TICKET_NOT_EDITABLE
    default_message = "This ticket cannot be edited in its current status."

    def __init__(self, *, ticket_id: UUID, status: str) -> None:
        super().__init__(
            message=f"Tickets in '{status}' status cannot be edited.",
            details=[
                ErrorDetail(
                    field="status",
                    message="Closed and cancelled tickets are read-only.",
                )
            ],
        )
        self.ticket_id = ticket_id
        self.status = status


class InvalidStatusTransitionError(UnprocessableEntityError):
    """Raised when a workflow transition is not permitted."""

    default_code = ErrorCode.INVALID_STATUS_TRANSITION
    default_message = "The requested status transition is not allowed."

    def __init__(
        self,
        *,
        from_status: str,
        to_status: str,
        allowed_targets: tuple[str, ...] = (),
    ) -> None:
        if allowed_targets:
            allowed_message = (
                f"Allowed transitions from {from_status}: {', '.join(allowed_targets)}."
            )
        else:
            allowed_message = (
                f"Transition from '{from_status}' to '{to_status}' is not allowed."
            )

        super().__init__(
            message=f"Cannot transition from {from_status} to {to_status}.",
            details=[ErrorDetail(field="status", message=allowed_message)],
        )
        self.from_status = from_status
        self.to_status = to_status
        self.allowed_targets = allowed_targets
