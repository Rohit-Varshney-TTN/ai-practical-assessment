"""MCP transport protocol."""

from __future__ import annotations

from typing import Any, Protocol, runtime_checkable

from apps.ai_assistant.mcp.client.schemas import ToolDefinition


@runtime_checkable
class MCPTransport(Protocol):
    async def connect(self) -> None: ...
    async def disconnect(self) -> None: ...
    async def list_tools(self) -> list[ToolDefinition]: ...
    async def call_tool(self, name: str, arguments: dict[str, Any]) -> Any: ...