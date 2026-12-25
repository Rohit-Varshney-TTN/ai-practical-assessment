"""Map natural-language status goals to the next allowed workflow step."""

from __future__ import annotations

from apps.ai_assistant.mcp.exceptions import MCPAuthorizationError
from apps.core.enums import TicketStatus
from apps.tickets.exceptions import InvalidStatusTransitionError
from apps.tickets.services.workflow import TicketStatusStateMachine, validate_status_transition


def resolve_effective_status_target(
    *,
    current: str | TicketStatus,
    requested: str | TicketStatus,
) -> TicketStatus:
    """
    Return ``requested`` when legal, otherwise the next step toward that goal.

    Users often say "close" while the ticket is still Open; the workflow requires
    Open → In Progress → Resolved → Closed.
    """
    machine = TicketStatusStateMachine()
    current_status = machine.normalize_status(current)
    requested_status = machine.normalize_status(requested)

    try:
        validate_status_transition(from_status=current_status, to_status=requested_status)
        return requested_status
    except InvalidStatusTransitionError:
        pass

    allowed = machine.get_allowed_targets(current_status)
    if not allowed:
        raise MCPAuthorizationError(
            "terminal_status",
            user_message=(
                f"This ticket is already **{current_status.label}** and cannot be changed further."
            ),
        )

    if requested_status == TicketStatus.CLOSED:
        if TicketStatus.CLOSED in allowed:
            return TicketStatus.CLOSED
        if TicketStatus.RESOLVED in allowed:
            return TicketStatus.RESOLVED
        if TicketStatus.IN_PROGRESS in allowed:
            return TicketStatus.IN_PROGRESS

    if requested_status == TicketStatus.RESOLVED:
        if TicketStatus.RESOLVED in allowed:
            return TicketStatus.RESOLVED
        if TicketStatus.IN_PROGRESS in allowed:
            return TicketStatus.IN_PROGRESS

    if requested_status in allowed:
        return requested_status

    allowed_labels = ", ".join(sorted(status.label for status in allowed))
    raise MCPAuthorizationError(
        "invalid_status_transition",
        user_message=(
            f"Cannot move this ticket from **{current_status.label}** to **{requested_status.label}** "
            f"in one step. Next allowed status(es): {allowed_labels}."
        ),
    )