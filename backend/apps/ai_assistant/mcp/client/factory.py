"""Factory helpers for MCP client components."""

from __future__ import annotations

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.mcp.client.adapter import MCPToolAdapter
from apps.ai_assistant.mcp.client.inprocess import InProcessMCPTransport
from apps.ai_assistant.mcp.client.stdio_transport import StdioMCPTransport
from apps.ai_assistant.mcp.client.transport import MCPTransport


def build_mcp_transport(settings: AssistantSettings | None = None) -> MCPTransport:
    resolved = settings or get_assistant_settings()
    if resolved.mcp_client_mode == "stdio":
        return StdioMCPTransport(settings=resolved)
    return InProcessMCPTransport()


async def create_mcp_tool_adapter(
    *,
    settings: AssistantSettings | None = None,
    transport: MCPTransport | None = None,
) -> MCPToolAdapter:
    selected = transport or build_mcp_transport(settings)
    return await MCPToolAdapter.create(selected)