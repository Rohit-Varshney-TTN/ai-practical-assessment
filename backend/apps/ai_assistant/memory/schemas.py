"""Pydantic DTOs for conversation memory."""

from __future__ import annotations

from typing import Any
from uuid import UUID

from pydantic import BaseModel, Field

from apps.ai_assistant.llm.base import LLMMessage


class ConversationSummarySnapshot(BaseModel):
    body: str
    structured: dict[str, Any] = Field(default_factory=dict)
    summarizes_through_sequence: int


class AgentMemoryContext(BaseModel):
    """Context package passed to the agent for a single user turn."""

    conversation_id: UUID
    user_message: str
    summary: ConversationSummarySnapshot | None = None
    recent_messages: list[LLMMessage] = Field(default_factory=list)
    referenced_ticket_ids: list[str] = Field(default_factory=list)
    resolved_ticket_ids: list[str] = Field(default_factory=list)
    memory_notice: str = Field(
        default=(
            "Conversation memory may be stale for ticket status. "
            "Use MCP tools for current ticket data."
        ),
    )