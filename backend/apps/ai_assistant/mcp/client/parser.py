"""Parse MCP SDK call_tool responses into application envelopes."""

from __future__ import annotations

import json
import logging
from typing import Any

from apps.ai_assistant.mcp.exceptions import MCPClientUnavailableError
from apps.ai_assistant.mcp.schemas import ToolEnvelope

logger = logging.getLogger("apps.ai_assistant.mcp.client.parser")


def envelope_from_toolkit_dict(payload: dict[str, Any]) -> ToolEnvelope:
    return ToolEnvelope.model_validate(payload)


def envelope_from_mcp_result(result: Any) -> ToolEnvelope:
    """
    Convert an MCP ``CallToolResult`` into a ``ToolEnvelope``.

    Tool output is treated as untrusted data — only JSON structure is parsed.
    """
    is_error = bool(getattr(result, "isError", False))
    if is_error:
        logger.info("mcp_tool_result_marked_error")
        raise MCPClientUnavailableError("MCP tool returned an error result.")

    texts: list[str] = []
    for block in getattr(result, "content", []) or []:
        text = getattr(block, "text", None)
        if isinstance(text, str) and text.strip():
            texts.append(text)

    if not texts:
        raise MCPClientUnavailableError("MCP tool returned empty content.")

    try:
        payload = json.loads(texts[0])
    except json.JSONDecodeError as exc:
        logger.warning("mcp_tool_malformed_json")
        raise MCPClientUnavailableError("MCP tool returned malformed JSON.") from exc

    if not isinstance(payload, dict):
        raise MCPClientUnavailableError("MCP tool returned unexpected payload.")

    return ToolEnvelope.model_validate(payload)