"""In-process MCP transport for tests and same-host deployments."""

from __future__ import annotations

import logging
from typing import Any

from apps.ai_assistant.mcp.client.registry import static_tool_definitions
from apps.ai_assistant.mcp.client.schemas import ToolDefinition
from asgiref.sync import sync_to_async

from apps.ai_assistant.mcp.exceptions import MCPClientUnavailableError
from apps.ai_assistant.mcp.toolkit import (
    add_ticket_comment,
    create_ticket_tool,
    get_ticket_details,
    search_tickets_tool,
    update_ticket_status,
)

logger = logging.getLogger("apps.ai_assistant.mcp.client.inprocess")

_HANDLERS = {
    "get_ticket_details": lambda arguments: get_ticket_details(arguments["ticket_id"]),
    "search_tickets": lambda arguments: search_tickets_tool(arguments["query"]),
    "create_ticket": lambda arguments: create_ticket_tool(
        arguments["title"],
        arguments["description"],
        arguments.get("priority", "medium"),
        arguments.get("confirmation_token"),
    ),
    "add_ticket_comment": lambda arguments: add_ticket_comment(
        arguments["ticket_id"],
        arguments["comment"],
    ),
    "update_ticket_status": lambda arguments: update_ticket_status(
        arguments["ticket_id"],
        arguments["status"],
        arguments.get("confirmation_token"),
    ),
}


class InProcessMCPTransport:
    """Invoke the MCP toolkit directly while preserving discovery semantics."""

    def __init__(self) -> None:
        self._connected = False

    async def connect(self) -> None:
        self._connected = True
        logger.info("mcp_inprocess_connected")

    async def disconnect(self) -> None:
        self._connected = False

    async def list_tools(self) -> list[ToolDefinition]:
        self._ensure_connected()
        return [
            ToolDefinition(name=name, description=description, input_schema=schema)
            for name, description, schema in static_tool_definitions()
        ]

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> dict[str, Any]:
        self._ensure_connected()
        handler = _HANDLERS.get(name)
        if handler is None:
            raise KeyError(name)
        return await sync_to_async(handler, thread_sensitive=True)(arguments)

    def _ensure_connected(self) -> None:
        if not self._connected:
            raise MCPClientUnavailableError("MCP transport is not connected.")