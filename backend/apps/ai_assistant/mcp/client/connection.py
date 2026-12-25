"""MCP connection lifecycle management."""

from __future__ import annotations

import logging
from typing import Self

from apps.ai_assistant.mcp.client.schemas import ToolDefinition
from apps.ai_assistant.mcp.client.transport import MCPTransport
from apps.ai_assistant.mcp.exceptions import MCPClientUnavailableError

logger = logging.getLogger("apps.ai_assistant.mcp.client.connection")


class MCPConnectionManager:
    """
    Discover tools once per connection and expose them to the tool adapter.

    Use as an async context manager to guarantee cleanup.
    """

    def __init__(self, transport: MCPTransport) -> None:
        self._transport = transport
        self._tools: list[ToolDefinition] = []
        self._connected = False

    async def __aenter__(self) -> Self:
        await self.connect()
        return self

    async def __aexit__(self, *args: object) -> None:
        await self.disconnect()

    async def connect(self) -> None:
        await self._transport.connect()
        discovered = await self._transport.list_tools()
        self._tools = discovered
        self._connected = True
        logger.info("mcp_connected tools_discovered=%s", len(self._tools))

    async def disconnect(self) -> None:
        if self._connected:
            await self._transport.disconnect()
        self._connected = False
        self._tools = []

    @property
    def tools(self) -> list[ToolDefinition]:
        return list(self._tools)

    @property
    def transport(self) -> MCPTransport:
        if not self._connected:
            raise MCPClientUnavailableError("MCP client is not connected.")
        return self._transport