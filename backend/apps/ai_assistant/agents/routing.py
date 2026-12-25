"""Explicit routing from intent to workflow capabilities."""

from __future__ import annotations

from dataclasses import dataclass

from apps.ai_assistant.agents.intents import AssistantIntent


@dataclass(frozen=True, slots=True)
class RoutePlan:
    use_memory: bool
    use_rag: bool
    use_mcp: bool
    mcp_tool: str | None
    requires_confirmation: bool
    combine_results: bool


def plan_route(intent: AssistantIntent) -> RoutePlan:
    """Map classified intent to RAG / MCP / memory capabilities."""
    if intent == AssistantIntent.KNOWLEDGE_BASE:
        return RoutePlan(
            use_memory=False,
            use_rag=True,
            use_mcp=False,
            mcp_tool=None,
            requires_confirmation=False,
            combine_results=False,
        )
    if intent == AssistantIntent.TICKET_INFO:
        return RoutePlan(
            use_memory=False,
            use_rag=False,
            use_mcp=True,
            mcp_tool="get_ticket_details",
            requires_confirmation=False,
            combine_results=False,
        )
    if intent == AssistantIntent.TICKET_SEARCH:
        return RoutePlan(
            use_memory=True,
            use_rag=False,
            use_mcp=True,
            mcp_tool="search_tickets",
            requires_confirmation=False,
            combine_results=False,
        )
    if intent == AssistantIntent.TICKET_CREATE:
        return RoutePlan(
            use_memory=False,
            use_rag=True,
            use_mcp=True,
            mcp_tool="create_ticket",
            requires_confirmation=True,
            combine_results=False,
        )
    if intent == AssistantIntent.TICKET_COMMENT:
        return RoutePlan(
            use_memory=True,
            use_rag=False,
            use_mcp=True,
            mcp_tool="add_ticket_comment",
            requires_confirmation=False,
            combine_results=False,
        )
    if intent == AssistantIntent.TICKET_STATUS_UPDATE:
        return RoutePlan(
            use_memory=True,
            use_rag=False,
            use_mcp=True,
            mcp_tool="update_ticket_status",
            requires_confirmation=True,
            combine_results=False,
        )
    if intent == AssistantIntent.FOLLOW_UP:
        return RoutePlan(
            use_memory=True,
            use_rag=False,
            use_mcp=True,
            mcp_tool="get_ticket_details",
            requires_confirmation=False,
            combine_results=False,
        )
    if intent == AssistantIntent.CONFIRMATION:
        return RoutePlan(
            use_memory=True,
            use_rag=False,
            use_mcp=True,
            mcp_tool=None,
            requires_confirmation=True,
            combine_results=False,
        )
    if intent == AssistantIntent.CANCELLATION:
        return RoutePlan(
            use_memory=False,
            use_rag=False,
            use_mcp=False,
            mcp_tool=None,
            requires_confirmation=False,
            combine_results=False,
        )
    if intent == AssistantIntent.UNSUPPORTED:
        return RoutePlan(
            use_memory=False,
            use_rag=True,
            use_mcp=False,
            mcp_tool=None,
            requires_confirmation=False,
            combine_results=True,
        )
    if intent == AssistantIntent.AMBIGUOUS:
        return RoutePlan(
            use_memory=True,
            use_rag=False,
            use_mcp=False,
            mcp_tool=None,
            requires_confirmation=False,
            combine_results=False,
        )
    return RoutePlan(
        use_memory=True,
        use_rag=True,
        use_mcp=False,
        mcp_tool=None,
        requires_confirmation=False,
        combine_results=True,
    )