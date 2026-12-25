"""Authorization checks aligned with existing API permission classes (DD-02)."""

from __future__ import annotations

from uuid import UUID

from apps.ai_assistant.mcp.auth.context import get_trusted_user
from apps.ai_assistant.mcp.exceptions import MCPAuthorizationError, MCPNotFoundError
from apps.core.enums import TicketStatus
from apps.tickets.exceptions import InvalidStatusTransitionError
from apps.tickets.models import Ticket
from apps.tickets.selectors import get_ticket_by_id
from apps.tickets.services.workflow import TicketStatusStateMachine
from apps.users.models import User


def authorize_ticket_access(*, ticket_id: UUID) -> tuple[Ticket, User]:
    """
    Verify the trusted user may read the ticket.

    Mirrors ``CanAccessTicket`` — active authenticated internal users may access
    any ticket in the single-tenant workspace.
    """
    user = get_trusted_user()
    ticket = get_ticket_by_id(ticket_id=ticket_id, prefetch_comments=True)
    if ticket is None:
        raise MCPNotFoundError("Ticket not found.")
    if not user.is_active:
        raise MCPAuthorizationError("User account is inactive.")
    return ticket, user


def authorize_ticket_comment(*, ticket_id: UUID) -> tuple[Ticket, User]:
    """Verify the trusted user may comment (same flat read access as API)."""
    return authorize_ticket_access(ticket_id=ticket_id)


def authorize_ticket_status_change(
    *,
    ticket_id: UUID,
    target_status: str | TicketStatus,
) -> tuple[Ticket, User]:
    """Verify read access and that the workflow allows the target status."""
    ticket, user = authorize_ticket_access(ticket_id=ticket_id)
    machine = TicketStatusStateMachine()
    try:
        machine.validate_transition(from_status=ticket.status, to_status=target_status)
    except InvalidStatusTransitionError as exc:
        allowed = machine.get_allowed_targets(ticket.status)
        current = TicketStatus(ticket.status)
        target = TicketStatus(target_status)
        allowed_labels = ", ".join(sorted(status.label for status in allowed)) or "none"
        raise MCPAuthorizationError(
            "Status transition is not allowed.",
            user_message=(
                f"Cannot change this ticket from **{current.label}** to **{target.label}** "
                f"in one step. Next allowed: {allowed_labels}."
            ),
        ) from exc
    return ticket, user