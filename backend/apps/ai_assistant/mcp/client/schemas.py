"""Schemas for MCP client tool discovery and invocation results."""

from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from apps.ai_assistant.mcp.schemas import ToolEnvelope


class ToolDefinition(BaseModel):
    name: str
    description: str
    input_schema: dict[str, Any] = Field(default_factory=dict)


class ToolInvocationResult(BaseModel):
    tool_name: str
    envelope: ToolEnvelope
    pending_user_context: dict[str, Any] | None = None

    @property
    def success(self) -> bool:
        return self.envelope.success