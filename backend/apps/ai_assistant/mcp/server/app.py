"""FastMCP application wiring tool handlers to the official MCP Python SDK."""

from __future__ import annotations

import logging

from mcp.server.fastmcp import FastMCP

from apps.ai_assistant.config import get_assistant_settings
from apps.ai_assistant.mcp.toolkit import (
    add_ticket_comment,
    create_ticket_tool,
    get_ticket_details,
    search_tickets_tool,
    update_ticket_status,
)

logger = logging.getLogger("apps.ai_assistant.mcp.server")


def build_mcp_server() -> FastMCP:
    settings = get_assistant_settings()
    mcp = FastMCP(
        "support-ticket-assistant",
        host="0.0.0.0",  # noqa: S104 — required for optional HTTP transport in dev
        port=8100,
    )

    @mcp.tool(
        name="get_ticket_details",
        description="Fetch a single ticket by UUID, including comment history.",
    )
    def get_ticket_details_tool(ticket_id: str) -> dict:
        return get_ticket_details(ticket_id)

    @mcp.tool(
        name="search_tickets",
        description="Search tickets by title or description text (not live KB/policy content).",
    )
    def search_tickets(query: str) -> dict:
        return search_tickets_tool(query)

    @mcp.tool(
        name="create_ticket",
        description=(
            "Create a support ticket. Requires a server-issued confirmation_token from a "
            "prior call without confirmation_token. Never pass user_id — auth is implicit."
        ),
    )
    def create_ticket(
        title: str,
        description: str,
        priority: str = "medium",
        confirmation_token: str | None = None,
    ) -> dict:
        return create_ticket_tool(title, description, priority, confirmation_token)

    @mcp.tool(
        name="add_ticket_comment",
        description="Add a comment to an existing ticket (allowed on terminal statuses).",
    )
    def add_ticket_comment_tool(ticket_id: str, comment: str) -> dict:
        return add_ticket_comment(ticket_id, comment)

    @mcp.tool(
        name="update_ticket_status",
        description=(
            "Transition a ticket's workflow status. Requires confirmation_token from a "
            "prior validation call. Enforces the application state machine."
        ),
    )
    def update_ticket_status_tool(
        ticket_id: str,
        status: str,
        confirmation_token: str | None = None,
    ) -> dict:
        return update_ticket_status(ticket_id, status, confirmation_token)

    logger.info(
        "mcp_server_configured transport_hint=%s timeout_seconds=%s",
        settings.mcp_transport,
        settings.mcp_request_timeout_seconds,
    )
    return mcp