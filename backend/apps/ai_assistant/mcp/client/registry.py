"""Approved MCP tools and argument validation (allowlist only)."""

from __future__ import annotations

from collections.abc import Callable
from typing import Any

from pydantic import BaseModel

from apps.ai_assistant.mcp.schemas import (
    AddCommentInput,
    CreateTicketInput,
    GetTicketDetailsInput,
    SearchTicketsInput,
    UpdateTicketStatusInput,
)

APPROVED_MCP_TOOLS: frozenset[str] = frozenset(
    {
        "get_ticket_details",
        "search_tickets",
        "create_ticket",
        "add_ticket_comment",
        "update_ticket_status",
    },
)

_TOOL_DESCRIPTIONS: dict[str, str] = {
    "get_ticket_details": "Fetch a single ticket by UUID, including comment history.",
    "search_tickets": "Search tickets by title or description text.",
    "create_ticket": (
        "Create a support ticket. Use confirmation_token from a prior preview call."
    ),
    "add_ticket_comment": "Add a comment to an existing ticket.",
    "update_ticket_status": (
        "Transition ticket status. Requires confirmation_token from a prior preview call."
    ),
}


def _create_ticket_args(args: dict[str, Any]) -> CreateTicketInput:
    return CreateTicketInput(
        title=args["title"],
        description=args["description"],
        priority=args.get("priority", "medium"),
        confirmation_token=args.get("confirmation_token"),
    )


_TOOL_VALIDATORS: dict[str, Callable[[dict[str, Any]], BaseModel]] = {
    "get_ticket_details": lambda args: GetTicketDetailsInput(**args),
    "search_tickets": lambda args: SearchTicketsInput(**args),
    "create_ticket": _create_ticket_args,
    "add_ticket_comment": lambda args: AddCommentInput(**args),
    "update_ticket_status": lambda args: UpdateTicketStatusInput(**args),
}


def validate_tool_arguments(tool_name: str, arguments: dict[str, Any]) -> dict[str, Any]:
    """Validate and normalize tool arguments before invocation."""
    if tool_name not in APPROVED_MCP_TOOLS:
        raise ValueError(f"Tool {tool_name!r} is not approved.")
    validator = _TOOL_VALIDATORS[tool_name]
    model = validator(arguments)
    return model.model_dump(exclude_none=True)


def static_tool_definitions() -> list[tuple[str, str, dict[str, Any]]]:
    """Tool metadata used when discovery runs in-process (mirrors the MCP server)."""
    models: dict[str, type[BaseModel]] = {
        "get_ticket_details": GetTicketDetailsInput,
        "search_tickets": SearchTicketsInput,
        "create_ticket": CreateTicketInput,
        "add_ticket_comment": AddCommentInput,
        "update_ticket_status": UpdateTicketStatusInput,
    }
    definitions: list[tuple[str, str, dict[str, Any]]] = []
    for name in sorted(APPROVED_MCP_TOOLS):
        schema = models[name].model_json_schema()
        definitions.append((name, _TOOL_DESCRIPTIONS[name], schema))
    return definitions