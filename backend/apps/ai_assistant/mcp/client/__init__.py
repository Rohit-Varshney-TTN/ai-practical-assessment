"""MCP client for ticket tool discovery and invocation."""

from apps.ai_assistant.mcp.client.adapter import MCPToolAdapter
from apps.ai_assistant.mcp.client.factory import build_mcp_transport, create_mcp_tool_adapter
from apps.ai_assistant.mcp.client.routing import suggests_rag, suggests_ticket_tool
from apps.ai_assistant.mcp.client.schemas import ToolDefinition, ToolInvocationResult

__all__ = [
    "MCPToolAdapter",
    "ToolDefinition",
    "ToolInvocationResult",
    "build_mcp_transport",
    "create_mcp_tool_adapter",
    "suggests_rag",
    "suggests_ticket_tool",
]