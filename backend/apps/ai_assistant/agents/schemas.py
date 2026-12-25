"""Orchestrator API schemas."""

from __future__ import annotations

from uuid import UUID

from pydantic import BaseModel, Field

from apps.ai_assistant.agents.intents import AssistantIntent


class AssistantCitation(BaseModel):
    source: str
    section: str


class PendingOperationView(BaseModel):
    tool_name: str
    summary: str | None = None
    status: str = "awaiting_confirmation"


class OperationOutcome(BaseModel):
    status: str
    tool_name: str | None = None
    ticket: dict | None = None


class AssistantTurnResult(BaseModel):
    conversation_id: UUID
    response: str
    intent: AssistantIntent | None = None
    execution_outcomes: list[str] = Field(default_factory=list)
    error_state: str | None = None
    citations: list[AssistantCitation] = Field(default_factory=list)
    pending_operation: PendingOperationView | None = None
    operation_outcome: OperationOutcome | None = None