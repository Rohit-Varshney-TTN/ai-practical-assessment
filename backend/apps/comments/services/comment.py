"""
Comment write operations.

Comments may be added to tickets in any status, including terminal states (DD-07).
"""

from __future__ import annotations

from uuid import UUID

from django.db import transaction

from apps.comments.models import Comment
from apps.core.constants import COMMENT_MAX_LENGTH
from apps.core.utils.validation import ensure_max_length, ensure_non_empty_string
from apps.tickets.exceptions import TicketNotFoundError
from apps.tickets.selectors import get_ticket_by_id
from apps.users.models import User


@transaction.atomic
def add_comment(
    *,
    ticket_id: UUID,
    message: str,
    created_by: User,
) -> Comment:
    """
    Add a comment to an existing ticket.

    The author is set from the authenticated user. Comments are allowed on
    terminal-state tickets to preserve collaboration history.
    """
    ticket = get_ticket_by_id(ticket_id=ticket_id, prefetch_comments=False)
    if ticket is None:
        raise TicketNotFoundError(ticket_id=ticket_id)

    normalized_message = ensure_max_length(
        ensure_non_empty_string(message, field_name="message"),
        field_name="message",
        max_length=COMMENT_MAX_LENGTH,
    )

    comment = Comment(
        ticket=ticket,
        message=normalized_message,
        created_by=created_by,
    )
    comment.full_clean()
    comment.save()
    return comment
