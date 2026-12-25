"""MCP tool handlers delegating to existing application services."""

from __future__ import annotations

import logging
from uuid import UUID

from django.db import DatabaseError
from pydantic import ValidationError as PydanticValidationError

from apps.ai_assistant.mcp.auth.context import get_trusted_user
from apps.ai_assistant.mcp.auth.policies import (
    authorize_ticket_access,
    authorize_ticket_comment,
    authorize_ticket_status_change,
)
from apps.ai_assistant.mcp.confirmation import ConfirmationStore
from apps.ai_assistant.mcp.duplicates import find_possible_duplicate_tickets
from apps.ai_assistant.mcp.exceptions import (
    MCPAuthorizationError,
    MCPError,
    MCPNotFoundError,
    MCPServiceUnavailableError,
    MCPValidationError,
)
from apps.ai_assistant.mcp.schemas import (
    AddCommentInput,
    CreateTicketInput,
    DuplicateTicketSummary,
    GetTicketDetailsInput,
    SearchTicketsInput,
    ToolEnvelope,
    ToolErrorBody,
    UpdateTicketStatusInput,
)
from apps.ai_assistant.mcp.serialization import serialize_ticket_detail, serialize_ticket_summary
from apps.comments.services.comment import add_comment
from apps.core.exceptions import ApplicationError
from apps.tickets.exceptions import InvalidStatusTransitionError, TicketNotFoundError
from apps.tickets.selectors import (
    apply_ticket_text_search,
    filter_tickets_by_assignee,
    filter_tickets_by_creator,
    get_ticket_by_id,
    list_tickets,
    search_tickets,
)
from apps.ai_assistant.agents.slots import OPEN_TICKET_STATUS_VALUES
from apps.ai_assistant.mcp.status_intent import resolve_effective_status_target
from apps.tickets.services.ticket import change_ticket_status, create_ticket

logger = logging.getLogger("apps.ai_assistant.mcp.toolkit")

_confirmation_store = ConfirmationStore()
_SEARCH_LIMIT = 25


def get_ticket_details(ticket_id: str) -> dict:
    """Return ticket fields and comments for a single ticket."""
    return _execute(_handle_get_ticket_details, ticket_id)


def search_tickets_tool(query: str) -> dict:
    """Search tickets by title or description."""
    return _execute(_handle_search_tickets, query)


def create_ticket_tool(
    title: str,
    description: str,
    priority: str = "medium",
    confirmation_token: str | None = None,
) -> dict:
    """Create a ticket after server-side confirmation (and duplicate review)."""
    return _execute(
        _handle_create_ticket,
        CreateTicketInput(
            title=title,
            description=description,
            priority=priority,  # type: ignore[arg-type]
            confirmation_token=confirmation_token,
        ),
    )


def add_ticket_comment(ticket_id: str, comment: str) -> dict:
    """Add a public comment to a ticket."""
    return _execute(
        _handle_add_ticket_comment,
        AddCommentInput(ticket_id=ticket_id, comment=comment),
    )


def update_ticket_status(
    ticket_id: str,
    status: str,
    confirmation_token: str | None = None,
) -> dict:
    """Transition ticket workflow status after explicit confirmation."""
    return _execute(
        _handle_update_ticket_status,
        UpdateTicketStatusInput(
            ticket_id=ticket_id,
            status=status,  # type: ignore[arg-type]
            confirmation_token=confirmation_token,
        ),
    )


def _execute(handler, *args) -> dict:  # noqa: ANN001
    try:
        return handler(*args).model_dump()
    except MCPError as exc:
        return _failure(code=exc.__class__.__name__, message=exc.user_message)
    except PydanticValidationError:
        return _failure(code="VALIDATION_ERROR", message=MCPValidationError.user_message)
    except DatabaseError as exc:
        logger.warning("mcp_database_error", exc_info=True)
        return _failure(
            code="SERVICE_UNAVAILABLE",
            message=MCPServiceUnavailableError.user_message,
        )
    except ApplicationError as exc:
        logger.info("mcp_application_error code=%s", getattr(exc, "default_code", "unknown"))
        return _failure(code="APPLICATION_ERROR", message=exc.message)
    except Exception:
        logger.exception("mcp_unhandled_error")
        return _failure(code="SERVICE_UNAVAILABLE", message=MCPServiceUnavailableError.user_message)


def _success(data: dict) -> ToolEnvelope:
    return ToolEnvelope(success=True, data=data)


def _failure(*, code: str, message: str) -> dict:
    return ToolEnvelope(
        success=False,
        error=ToolErrorBody(code=code, message=message),
    ).model_dump()


def _parse_ticket_id(raw: str) -> UUID:
    try:
        return UUID(raw.strip())
    except ValueError as exc:
        raise MCPValidationError("ticket_id must be a valid UUID.") from exc


def _handle_get_ticket_details(ticket_id: str) -> ToolEnvelope:
    parsed = GetTicketDetailsInput(ticket_id=ticket_id)
    ticket_uuid = _parse_ticket_id(parsed.ticket_id)
    ticket, _user = authorize_ticket_access(ticket_id=ticket_uuid)
    return _success({"ticket": serialize_ticket_detail(ticket)})


def _handle_search_tickets(query: str) -> ToolEnvelope:
    from apps.ai_assistant.agents.slots import resolve_ticket_search_scope, resolve_ticket_status_filter

    parsed = SearchTicketsInput(query=query)
    user = get_trusted_user()
    scope, text_query = resolve_ticket_search_scope(parsed.query)
    status_filter = resolve_ticket_status_filter(parsed.query)
    queryset = list_tickets()
    list_label = "matching"
    if scope == "assigned":
        queryset = filter_tickets_by_assignee(assignee_id=user.id)
        list_label = "assigned_to_you"
        if text_query:
            queryset = apply_ticket_text_search(queryset=queryset, query=text_query)
    elif scope == "created":
        queryset = filter_tickets_by_creator(creator_id=user.id)
        list_label = "created_by_you"
        if text_query:
            queryset = apply_ticket_text_search(queryset=queryset, query=text_query)
    elif scope == "all":
        queryset = list_tickets()
        list_label = "all"
    elif text_query:
        queryset = search_tickets(query=text_query)
    else:
        queryset = queryset.none()

    if status_filter:
        queryset = queryset.filter(status__in=status_filter)
        if set(status_filter) == set(OPEN_TICKET_STATUS_VALUES):
            if list_label == "created_by_you":
                list_label = "created_by_you_open"
            elif list_label == "assigned_to_you":
                list_label = "assigned_to_you_open"
            else:
                list_label = "open"

    results = list(queryset.order_by("-updated_at")[:_SEARCH_LIMIT])
    return _success(
        {
            "count": len(results),
            "list_scope": list_label,
            "tickets": [serialize_ticket_summary(ticket) for ticket in results],
        },
    )


def _handle_create_ticket(payload: CreateTicketInput) -> ToolEnvelope:
    user = get_trusted_user()
    operation = "create_ticket"
    body = {
        "title": payload.title,
        "description": payload.description,
        "priority": payload.priority.value,
    }

    if payload.confirmation_token:
        _confirmation_store.consume(
            user_id=user.id,
            token=payload.confirmation_token,
            operation=operation,
            payload=body,
        )
        ticket = create_ticket(
            title=payload.title,
            description=payload.description,
            priority=payload.priority,
            created_by=user,
        )
        return _success(
            {
                "status": "completed",
                "ticket": serialize_ticket_summary(ticket),
            },
        )

    duplicates = find_possible_duplicate_tickets(creator_id=user.id, title=payload.title)
    token, _fingerprint = _confirmation_store.issue(
        user_id=user.id,
        operation=operation,
        payload=body,
    )
    response: dict[str, object] = {
        "status": "confirmation_required",
        "confirmation_token": token,
        "operation": operation,
        "summary": (
            f"Create ticket '{payload.title}' with priority {payload.priority.value}."
        ),
        "expires_in_seconds": _confirmation_store.ttl_seconds(),
    }
    if duplicates:
        response["status"] = "duplicate_review"
        response["possible_duplicates"] = [
            DuplicateTicketSummary(
                id=str(item.id),
                title=item.title,
                status=item.status,
                priority=item.priority,
            ).model_dump()
            for item in duplicates
        ]
        response["message"] = (
            "Possible duplicate tickets were found. Confirm to create a new ticket "
            "anyway, or update the existing ticket through comments or edits."
        )
    return _success(response)


def _handle_add_ticket_comment(payload: AddCommentInput) -> ToolEnvelope:
    ticket_uuid = _parse_ticket_id(payload.ticket_id)
    _ticket, user = authorize_ticket_comment(ticket_id=ticket_uuid)
    comment = add_comment(
        ticket_id=ticket_uuid,
        message=payload.comment,
        created_by=user,
    )
    return _success({"comment": {"id": str(comment.id), "message": comment.message}})


def _handle_update_ticket_status(payload: UpdateTicketStatusInput) -> ToolEnvelope:
    user = get_trusted_user()
    ticket_uuid = _parse_ticket_id(payload.ticket_id)
    ticket = get_ticket_by_id(ticket_id=ticket_uuid)
    if ticket is None:
        raise MCPNotFoundError("Ticket not found.")
    effective_status = resolve_effective_status_target(
        current=ticket.status,
        requested=payload.status,
    )
    operation = "update_ticket_status"
    body = {"ticket_id": str(ticket_uuid), "status": effective_status.value}

    if payload.confirmation_token:
        _confirmation_store.consume(
            user_id=user.id,
            token=payload.confirmation_token,
            operation=operation,
            payload=body,
        )
        try:
            updated = change_ticket_status(ticket_id=ticket_uuid, status=effective_status.value)
        except InvalidStatusTransitionError as exc:
            raise MCPAuthorizationError("Status transition is not allowed.") from exc
        except TicketNotFoundError as exc:
            raise MCPNotFoundError("Ticket not found.") from exc
        return _success(
            {
                "status": "completed",
                "ticket": serialize_ticket_summary(updated),
            },
        )

    ticket, _authorized_user = authorize_ticket_status_change(
        ticket_id=ticket_uuid,
        target_status=effective_status.value,
    )
    goal_note = ""
    if effective_status != payload.status:
        goal_note = (
            f" (first step toward {payload.status.label}; "
            f"workflow requires intermediate statuses)"
        )
    token, _ = _confirmation_store.issue(user_id=user.id, operation=operation, payload=body)
    return _success(
        {
            "status": "confirmation_required",
            "confirmation_token": token,
            "operation": operation,
            "summary": (
                f"Change ticket '{ticket.title}' status from {ticket.status} "
                f"to {effective_status.value}.{goal_note}"
            ),
            "expires_in_seconds": _confirmation_store.ttl_seconds(),
        },
    )