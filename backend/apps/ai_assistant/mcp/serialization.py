"""Serialize domain objects for MCP tool responses."""

from __future__ import annotations

from apps.comments.models import Comment
from apps.tickets.models import Ticket


def serialize_ticket_summary(ticket: Ticket) -> dict[str, str | None]:
    return {
        "id": str(ticket.id),
        "title": ticket.title,
        "description": ticket.description,
        "status": ticket.status,
        "priority": ticket.priority,
        "assigned_user_email": ticket.assigned_to.email if ticket.assigned_to else None,
        "created_by_email": ticket.created_by.email,
        "created_at": ticket.created_at.isoformat().replace("+00:00", "Z"),
        "updated_at": ticket.updated_at.isoformat().replace("+00:00", "Z"),
    }


def serialize_comment(comment: Comment) -> dict[str, str]:
    return {
        "id": str(comment.id),
        "message": comment.message,
        "created_by_email": comment.created_by.email,
        "created_at": comment.created_at.isoformat().replace("+00:00", "Z"),
    }


def serialize_ticket_detail(ticket: Ticket) -> dict[str, object]:
    data = serialize_ticket_summary(ticket)
    comments = [serialize_comment(comment) for comment in ticket.comments.all()]
    data["comments"] = comments
    return data