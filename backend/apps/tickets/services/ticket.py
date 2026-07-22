"""
Ticket write operations and workflow enforcement.

All ticket mutations run through these services so views and serializers
remain thin orchestration layers.
"""

from __future__ import annotations

from uuid import UUID

from django.db import transaction

from apps.core.constants import DESCRIPTION_MAX_LENGTH, TITLE_MAX_LENGTH
from apps.core.enums import TicketPriority, TicketStatus
from apps.core.utils.validation import ensure_max_length, ensure_non_empty_string
from apps.tickets.exceptions import TicketNotEditableError, TicketNotFoundError
from apps.tickets.models import Ticket
from apps.tickets.selectors import get_ticket_by_id
from apps.tickets.services.workflow import validate_status_transition
from apps.users.exceptions import UserNotFoundError
from apps.users.models import User
from apps.users.selectors import get_user_by_id


def _get_ticket_or_raise(*, ticket_id: UUID) -> Ticket:
    ticket = get_ticket_by_id(ticket_id=ticket_id, prefetch_comments=False)
    if ticket is None:
        raise TicketNotFoundError(ticket_id=ticket_id)
    return ticket


def _ensure_ticket_editable(*, ticket: Ticket) -> None:
    if TicketStatus(ticket.status).is_terminal:
        raise TicketNotEditableError(ticket_id=ticket.id, status=ticket.status)


def _resolve_assignee(*, assignee_id: UUID | None) -> User | None:
    if assignee_id is None:
        return None

    assignee = get_user_by_id(user_id=assignee_id, active_only=True)
    if assignee is None:
        raise UserNotFoundError(user_id=assignee_id)
    return assignee


@transaction.atomic
def create_ticket(
    *,
    title: str,
    description: str,
    created_by: User,
    priority: str | TicketPriority = TicketPriority.MEDIUM,
    assigned_to: User | None = None,
    assignee_id: UUID | None = None,
) -> Ticket:
    """
    Create a new support ticket.

    ``created_by`` is set from the authenticated user and cannot be changed later.
    An optional assignee must reference an active user.
    """
    normalized_title = ensure_max_length(
        ensure_non_empty_string(title, field_name="title"),
        field_name="title",
        max_length=TITLE_MAX_LENGTH,
    )
    normalized_description = ensure_max_length(
        ensure_non_empty_string(description, field_name="description"),
        field_name="description",
        max_length=DESCRIPTION_MAX_LENGTH,
    )

    assignee = assigned_to
    if assignee is None and assignee_id is not None:
        assignee = _resolve_assignee(assignee_id=assignee_id)

    ticket = Ticket(
        title=normalized_title,
        description=normalized_description,
        priority=priority,
        status=TicketStatus.OPEN,
        created_by=created_by,
        assigned_to=assignee,
    )
    ticket.full_clean()
    ticket.save()
    return ticket


@transaction.atomic
def update_ticket(
    *,
    ticket_id: UUID,
    title: str | None = None,
    description: str | None = None,
    priority: str | TicketPriority | None = None,
) -> Ticket:
    """
    Update editable ticket fields.

    Status, assignment, and audit fields are managed by dedicated services.
    Terminal-state tickets cannot be updated (DD-06).
    """
    ticket = _get_ticket_or_raise(ticket_id=ticket_id)
    _ensure_ticket_editable(ticket=ticket)

    if title is not None:
        ticket.title = ensure_max_length(
            ensure_non_empty_string(title, field_name="title"),
            field_name="title",
            max_length=TITLE_MAX_LENGTH,
        )

    if description is not None:
        ticket.description = ensure_max_length(
            ensure_non_empty_string(description, field_name="description"),
            field_name="description",
            max_length=DESCRIPTION_MAX_LENGTH,
        )

    if priority is not None:
        ticket.priority = priority

    ticket.full_clean()
    ticket.save()
    return ticket


@transaction.atomic
def assign_ticket(
    *,
    ticket_id: UUID,
    assigned_to: User | None = None,
    assignee_id: UUID | None = None,
) -> Ticket:
    """
    Assign or unassign a ticket.

    Pass ``assigned_to=None`` and omit ``assignee_id`` to clear assignment.
    Terminal-state tickets cannot be reassigned (DD-06).
    """
    ticket = _get_ticket_or_raise(ticket_id=ticket_id)
    _ensure_ticket_editable(ticket=ticket)

    if assigned_to is not None:
        if not assigned_to.is_active:
            raise UserNotFoundError(user_id=assigned_to.id)
        ticket.assigned_to = assigned_to
    elif assignee_id is not None:
        ticket.assigned_to = _resolve_assignee(assignee_id=assignee_id)
    else:
        ticket.assigned_to = None

    ticket.full_clean()
    ticket.save()
    return ticket


@transaction.atomic
def change_ticket_status(
    *,
    ticket_id: UUID,
    status: str | TicketStatus,
) -> Ticket:
    """
    Transition a ticket to a new workflow status.

    Validates against the allowed transition matrix. Terminal states accept no
    further transitions.
    """
    ticket = _get_ticket_or_raise(ticket_id=ticket_id)
    validate_status_transition(from_status=ticket.status, to_status=status)

    target_status = TicketStatus(status)
    if ticket.status == target_status:
        return ticket

    ticket.status = target_status
    ticket.full_clean()
    ticket.save()
    return ticket
