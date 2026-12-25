"""Typed workflow state for the support assistant orchestrator."""

from __future__ import annotations

from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field

from apps.ai_assistant.agents.intents import AssistantIntent
from apps.ai_assistant.agents.routing import RoutePlan
from apps.ai_assistant.llm.base import LLMMessage
from apps.ai_assistant.memory.schemas import ConversationSummarySnapshot
from apps.ai_assistant.rag.schemas import GroundedAnswer

WorkflowPhase = Literal[
    "receive",
    "load_auth",
    "load_memory",
    "classify",
    "identify_gaps",
    "plan",
    "retrieve_rag",
    "execute_mcp",
    "merge",
    "confirmation",
    "respond",
    "save",
    "done",
]


class AuthenticatedUserContext(BaseModel):
    """Trusted auth snapshot — set only by the application layer."""

    user_id: UUID
    email: str
    is_active: bool

    model_config = {"frozen": True}


class PendingOperation(BaseModel):
    tool_name: str
    arguments: dict[str, Any] = Field(default_factory=dict)
    confirmation_token: str | None = None
    summary: str | None = None
    status: str = "awaiting_confirmation"


class McpStepResult(BaseModel):
    tool_name: str
    success: bool
    data: dict[str, Any] | None = None
    error_code: str | None = None
    error_message: str | None = None
    pending: PendingOperation | None = None


class AssistantWorkflowState(BaseModel):
    """Mutable state passed between workflow steps (LLM cannot alter auth fields)."""

    user_message: str
    auth: AuthenticatedUserContext
    conversation_id: UUID | None = None
    conversation_summary: ConversationSummarySnapshot | None = None
    conversation_history: list[LLMMessage] = Field(default_factory=list)
    referenced_ticket_ids: list[str] = Field(default_factory=list)
    resolved_ticket_ids: list[str] = Field(default_factory=list)

    intent: AssistantIntent | None = None
    route_plan: RoutePlan | None = None
    missing_fields: list[str] = Field(default_factory=list)
    ticket_draft: dict[str, Any] | None = None

    rag_result: GroundedAnswer | None = None
    mcp_results: list[McpStepResult] = Field(default_factory=list)
    pending_operation: PendingOperation | None = None
    confirmation_state: Literal["none", "awaiting", "confirmed", "cancelled"] = "none"

    final_response: str | None = None
    error_state: str | None = None
    phase: WorkflowPhase = "receive"
    step_count: int = 0
    tool_calls_executed: int = 0
    execution_outcomes: list[str] = Field(default_factory=list)

    model_config = {"validate_assignment": True}