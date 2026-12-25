"""Explicit state-machine orchestration (LangGraph-compatible step model)."""

from __future__ import annotations

import asyncio
import logging
from typing import Any
from uuid import UUID

from apps.ai_assistant.agents.config import MAX_MCP_TOOL_CALLS_PER_TURN, MAX_WORKFLOW_STEPS
from apps.ai_assistant.agents.intents import AssistantIntent, classify_intent
from apps.ai_assistant.agents.prompts import build_response_system_instruction, format_context_block
from apps.ai_assistant.agents.routing import plan_route
from apps.ai_assistant.agents.slots import (
    extract_comment_ticket_title_hint,
    extract_search_query,
    extract_ticket_create_draft,
    looks_like_comment_slot_fill,
    resolve_comment_body,
)
from apps.ai_assistant.llm.base import LLMMessage
from apps.tickets.selectors import find_ticket_ids_by_title_search
from apps.ai_assistant.agents.state import (
    AssistantWorkflowState,
    McpStepResult,
    PendingOperation,
)
from asgiref.sync import sync_to_async

from apps.ai_assistant.llm.service import LLMService
from apps.ai_assistant.mcp.auth.context import mcp_user_context
from apps.ai_assistant.mcp.client.adapter import MCPToolAdapter
from apps.ai_assistant.mcp.exceptions import MCPClientError, MCPClientUnavailableError
from apps.ai_assistant.memory.references import extract_ticket_ids_from_text
from apps.ai_assistant.models import AssistantConversation
from apps.ai_assistant.services.grounded_answer import GroundedAnswerService
from apps.ai_assistant.agents.user_responses import (
    format_add_ticket_comment_response,
    try_deterministic_user_response,
)
from apps.ai_assistant.security.audit import log_mcp_tool_invocation
from apps.ai_assistant.security.trust_boundary import sanitize_user_facing_reply
from apps.users.models import User

logger = logging.getLogger("apps.ai_assistant.agents.workflow")


async def _persist_conversation_pending(
    conversation: AssistantConversation,
    payload: dict | None,
) -> None:
    conversation.pending_operation = payload
    await sync_to_async(conversation.save)(
        update_fields=["pending_operation", "updated_at"],
    )


class AssistantWorkflow:
    """
    Deterministic orchestration graph.

    Steps mirror a LangGraph pipeline; implemented explicitly for Python 3.14
    compatibility without requiring the LangGraph runtime.
    """

    def __init__(
        self,
        *,
        rag: GroundedAnswerService,
        llm: LLMService,
    ) -> None:
        self._rag = rag
        self._llm = llm

    async def run(
        self,
        state: AssistantWorkflowState,
        *,
        conversation: AssistantConversation,
        user: User,
        mcp: MCPToolAdapter,
    ) -> AssistantWorkflowState:
        while state.phase != "done" and state.step_count < MAX_WORKFLOW_STEPS:
            state.step_count += 1
            state = await self._dispatch(state, conversation=conversation, user=user, mcp=mcp)
        if state.phase != "done":
            state.error_state = state.error_state or "The assistant workflow exceeded safe step limits."
            state.final_response = state.final_response or (
                "I could not complete that request safely. Please try again or rephrase."
            )
            state.phase = "done"
        return state

    async def _dispatch(
        self,
        state: AssistantWorkflowState,
        *,
        conversation: AssistantConversation,
        user: User,
        mcp: MCPToolAdapter,
    ) -> AssistantWorkflowState:
        phase = state.phase
        if phase == "classify":
            return self._classify_intent(state, conversation=conversation)
        if phase == "identify_gaps":
            return self._identify_gaps(state)
        if phase == "plan":
            return await self._plan_next_step(state, conversation=conversation)
        if phase == "retrieve_rag":
            return await self._run_rag(state)
        if phase == "execute_mcp":
            return await self._run_mcp(state, user=user, mcp=mcp, conversation=conversation)
        if phase == "confirmation":
            return await self._run_confirmation(state, user=user, mcp=mcp, conversation=conversation)
        if phase == "merge":
            return self._merge_results(state)
        if phase == "respond":
            return await self._generate_response(state)
        if phase == "save":
            state.phase = "done"
            return state
        state.phase = "done"
        return state

    def _classify_intent(
        self,
        state: AssistantWorkflowState,
        *,
        conversation: AssistantConversation,
    ) -> AssistantWorkflowState:
        has_pending = conversation.pending_operation is not None
        state.intent = classify_intent(
            state.user_message,
            has_pending_operation=has_pending,
            has_conversation_ticket_refs=bool(state.referenced_ticket_ids),
            last_assistant_message=_last_assistant_message_content(state.conversation_history),
        )
        state.route_plan = plan_route(state.intent)
        state.execution_outcomes.append(f"intent={state.intent}")
        state.phase = "identify_gaps"
        return state

    def _identify_gaps(self, state: AssistantWorkflowState) -> AssistantWorkflowState:
        assert state.intent is not None
        missing: list[str] = []

        if state.intent == AssistantIntent.TICKET_CREATE:
            draft = extract_ticket_create_draft(state.user_message)
            state.ticket_draft = draft
            if len(draft.get("title", "")) < 3:
                missing.append("title")
            if len(draft.get("description", "")) < 10:
                missing.append("description")
            if not (draft.get("priority") or "").strip():
                missing.append("priority")

        if state.intent == AssistantIntent.TICKET_COMMENT:
            last_assistant = _last_assistant_message_content(state.conversation_history)
            ticket_ids = list(state.resolved_ticket_ids or [])
            ticket_ids.extend(extract_ticket_ids_from_text(state.user_message))
            if not ticket_ids and looks_like_comment_slot_fill(
                user_message=state.user_message,
                last_assistant_message=last_assistant,
            ):
                ticket_ids.extend(state.referenced_ticket_ids or [])
            if not ticket_ids:
                hint = extract_comment_ticket_title_hint(state.user_message)
                if hint:
                    uuid_hint = extract_ticket_ids_from_text(hint)
                    if uuid_hint:
                        ticket_ids.extend(uuid_hint)
                    else:
                        ticket_ids.extend(find_ticket_ids_by_title_search(query=hint, limit=1))
            if ticket_ids:
                state.resolved_ticket_ids = ticket_ids
            if not state.resolved_ticket_ids:
                missing.append("ticket_id")
            if not resolve_comment_body(
                state.user_message,
                last_assistant_message=last_assistant,
            ):
                missing.append("comment")

        if state.intent in {AssistantIntent.TICKET_INFO, AssistantIntent.FOLLOW_UP}:
            if not state.resolved_ticket_ids and not extract_ticket_ids_from_text(state.user_message):
                missing.append("ticket_id")

        if state.intent == AssistantIntent.TICKET_SEARCH and len(state.user_message.strip()) < 4:
            missing.append("search_query")

        state.missing_fields = missing
        state.phase = "plan"
        return state

    async def _plan_next_step(
        self,
        state: AssistantWorkflowState,
        *,
        conversation: AssistantConversation | None = None,
    ) -> AssistantWorkflowState:
        if state.intent == AssistantIntent.CANCELLATION:
            state.confirmation_state = "cancelled"
            state.pending_operation = None
            if conversation is not None:
                await _persist_conversation_pending(conversation, None)
            state.final_response = (
                "Understood — I cancelled the pending operation. "
                "Let me know if you want to start again."
            )
            state.execution_outcomes.append("confirmation_cancelled")
            state.phase = "save"
            return state

        if state.missing_fields:
            state.final_response = _clarification_message(state)
            state.phase = "save"
            return state

        assert state.route_plan is not None

        if state.intent == AssistantIntent.CONFIRMATION:
            state.confirmation_state = "confirmed"
            state.phase = "confirmation"
            return state

        if state.intent == AssistantIntent.AMBIGUOUS:
            state.final_response = (
                "Could you share a bit more detail? "
                "For example, are you asking about a policy, an existing ticket, or creating a new one?"
            )
            state.phase = "save"
            return state

        if state.route_plan.use_rag and state.rag_result is None:
            state.phase = "retrieve_rag"
            return state

        if state.route_plan.use_mcp and not _mcp_satisfied(state):
            state.phase = "execute_mcp"
            return state

        if state.route_plan.combine_results:
            state.phase = "merge"
            return state

        state.phase = "respond"
        return state

    async def _run_rag(self, state: AssistantWorkflowState) -> AssistantWorkflowState:
        try:
            state.rag_result = await self._rag.answer_knowledge_question(state.user_message)
            state.execution_outcomes.append(
                f"rag={'abstained' if state.rag_result.abstained else 'grounded'}",
            )
        except Exception:
            logger.warning("workflow_rag_failed", exc_info=True)
            state.error_state = "Knowledge search is temporarily unavailable."
            state.execution_outcomes.append("rag=error")
        state.phase = "plan"
        return state

    async def _run_mcp(
        self,
        state: AssistantWorkflowState,
        *,
        user: User,
        mcp: MCPToolAdapter,
        conversation: AssistantConversation,
    ) -> AssistantWorkflowState:
        if state.tool_calls_executed >= MAX_MCP_TOOL_CALLS_PER_TURN:
            state.error_state = "Ticket tool call limit reached for this turn."
            state.phase = "respond"
            return state

        assert state.route_plan is not None
        tool_name = state.route_plan.mcp_tool
        if tool_name is None:
            state.phase = "respond"
            return state

        arguments = _build_tool_arguments(state, tool_name)
        if arguments is None:
            state.missing_fields = ["required_details"]
            state.final_response = _clarification_message(state)
            state.phase = "save"
            return state

        try:
            with mcp_user_context(user):
                result = await asyncio.wait_for(
                    mcp.invoke(tool_name, arguments),
                    timeout=30.0,
                )
        except TimeoutError:
            state.error_state = "Ticket services timed out."
            state.execution_outcomes.append(f"mcp:{tool_name}=timeout")
            state.phase = "respond"
            return state
        except MCPClientError as exc:
            state.error_state = exc.user_message
            state.mcp_results.append(
                McpStepResult(
                    tool_name=tool_name,
                    success=False,
                    error_code=exc.__class__.__name__,
                    error_message=exc.user_message,
                ),
            )
            state.execution_outcomes.append(f"mcp:{tool_name}=unavailable")
            state.phase = "respond"
            return state

        state.tool_calls_executed += 1
        step = _result_from_invocation(tool_name, result, fallback_arguments=arguments)
        state.mcp_results.append(step)
        log_mcp_tool_invocation(
            user_id=user.id,
            tool_name=tool_name,
            success=step.success,
            error_code=step.error_code,
        )

        if step.pending and state.route_plan.requires_confirmation:
            step.pending.arguments = arguments
            state.pending_operation = step.pending
            state.confirmation_state = "awaiting"
            await _persist_conversation_pending(conversation, step.pending.model_dump())
            state.final_response = _confirmation_prompt(step.pending)
            state.execution_outcomes.append(f"mcp:{tool_name}=awaiting_confirmation")
            state.phase = "save"
            return state

        if step.success:
            state.execution_outcomes.append(f"mcp:{tool_name}=success")
            if tool_name == "add_ticket_comment":
                ticket_id = str(arguments.get("ticket_id") or "")
                state.final_response = format_add_ticket_comment_response(
                    step.data or {},
                    ticket_id=ticket_id,
                )
                state.phase = "save"
                return state
        else:
            state.execution_outcomes.append(f"mcp:{tool_name}=failed")

        if state.route_plan.combine_results:
            state.phase = "merge"
        else:
            state.phase = "plan"
        return state

    async def _run_confirmation(
        self,
        state: AssistantWorkflowState,
        *,
        user: User,
        mcp: MCPToolAdapter,
        conversation: AssistantConversation,
    ) -> AssistantWorkflowState:
        pending = state.pending_operation
        if pending is None and conversation.pending_operation:
            pending = PendingOperation.model_validate(conversation.pending_operation)
            state.pending_operation = pending

        if pending is None or not pending.confirmation_token:
            state.final_response = "There is no pending operation to confirm."
            state.phase = "save"
            return state

        if state.tool_calls_executed >= MAX_MCP_TOOL_CALLS_PER_TURN:
            state.error_state = "Ticket tool call limit reached for this turn."
            state.phase = "respond"
            return state

        arguments = dict(pending.arguments)
        arguments["confirmation_token"] = pending.confirmation_token

        try:
            with mcp_user_context(user):
                result = await asyncio.wait_for(
                    mcp.invoke(pending.tool_name, arguments),
                    timeout=30.0,
                )
        except (TimeoutError, MCPClientError) as exc:
            message = getattr(exc, "user_message", "Ticket services are unavailable.")
            state.error_state = message
            state.phase = "respond"
            return state

        state.tool_calls_executed += 1
        step = _result_from_invocation(pending.tool_name, result, fallback_arguments=arguments)
        state.mcp_results.append(step)
        log_mcp_tool_invocation(
            user_id=user.id,
            tool_name=pending.tool_name,
            success=step.success,
            error_code=step.error_code,
        )
        await _persist_conversation_pending(conversation, None)
        state.pending_operation = None
        state.confirmation_state = "none"
        state.execution_outcomes.append(f"confirmed:{pending.tool_name}={'ok' if step.success else 'fail'}")
        state.phase = "respond"
        return state

    def _merge_results(self, state: AssistantWorkflowState) -> AssistantWorkflowState:
        if state.intent == AssistantIntent.UNSUPPORTED and state.rag_result and state.rag_result.abstained:
            state.final_response = (
                "I cannot help with that request. "
                "For account security issues, contact your administrator through approved channels."
            )
            state.phase = "save"
            return state
        state.phase = "respond"
        return state

    async def _generate_response(self, state: AssistantWorkflowState) -> AssistantWorkflowState:
        if state.final_response:
            state.final_response = sanitize_user_facing_reply(state.final_response)
            state.phase = "save"
            return state

        deterministic = try_deterministic_user_response(state)
        if deterministic is not None:
            state.final_response = sanitize_user_facing_reply(deterministic)
            state.execution_outcomes.append("response=deterministic")
            state.phase = "save"
            return state

        if state.intent == AssistantIntent.TICKET_COMMENT and not any(
            step.success and step.tool_name == "add_ticket_comment" for step in state.mcp_results
        ):
            state.final_response = sanitize_user_facing_reply(
                state.error_state
                or (
                    "I could not add that comment to the ticket. "
                    "Share the ticket ID and the exact comment text, or add it from the ticket page."
                ),
            )
            state.execution_outcomes.append("response=comment_blocked_without_mcp")
            state.phase = "save"
            return state

        context_block = format_context_block(state)
        system = build_response_system_instruction(state)
        if context_block:
            system = f"{system}\n\n{context_block}"

        try:
            response = await self._llm.complete_user_query(
                user_query=state.user_message,
                conversation=state.conversation_history,
                system_instruction=system,
                temperature=0.2,
            )
            state.final_response = sanitize_user_facing_reply(response.content)
        except Exception:
            logger.warning("workflow_response_generation_failed", exc_info=True)
            state.final_response = sanitize_user_facing_reply(_fallback_response(state))
            state.error_state = state.error_state or "Response generation degraded."

        state.execution_outcomes.append("response=generated")
        state.phase = "save"
        return state


def _last_assistant_message_content(history: list[LLMMessage]) -> str | None:
    for message in reversed(history):
        if message.role == "assistant":
            return message.content
    return None


def _mcp_satisfied(state: AssistantWorkflowState) -> bool:
    if not state.route_plan or not state.route_plan.use_mcp:
        return True
    if state.intent == AssistantIntent.TICKET_CREATE and state.confirmation_state == "awaiting":
        return True
    return bool(state.mcp_results)


def _clarification_message(state: AssistantWorkflowState) -> str:
    create_fields = {"title", "description", "priority"} & set(state.missing_fields)
    if create_fields:
        return (
            "To create a ticket, please provide:\n"
            "• **Title** — short summary of the issue\n"
            "• **Description** — what happened, who is affected, and any errors\n"
            "• **Priority** — low, medium, high, or critical\n"
            "• **Assignee** (optional) — email or name, or say unassigned\n\n"
            "New tickets are created as **Open**. You can reply in one message, for example:\n"
            "Title: VPN login fails\n"
            "Description: Users cannot authenticate after MFA since this morning.\n"
            "Priority: high"
        )
    if "ticket_id" in state.missing_fields:
        return (
            "Which ticket should I use? Share the ticket ID or describe the ticket "
            "(for example, your refund request from earlier)."
        )
    if "comment" in state.missing_fields:
        return "What comment should I add to the ticket?"
    if "search_query" in state.missing_fields:
        return "What should I search for in your tickets?"
    return "I need a bit more information before I can continue."


def _confirmation_prompt(pending: PendingOperation) -> str:
    summary = pending.summary or pending.tool_name
    return (
        f"{summary}\n\n"
        "Reply **yes** to confirm or **no** to cancel. "
        "I will only run this after you confirm."
    )


def _build_tool_arguments(state: AssistantWorkflowState, tool_name: str) -> dict[str, Any] | None:
    if tool_name == "get_ticket_details":
        ticket_ids = state.resolved_ticket_ids or extract_ticket_ids_from_text(state.user_message)
        if not ticket_ids:
            return None
        return {"ticket_id": ticket_ids[0]}

    if tool_name == "search_tickets":
        return {"query": state.user_message.strip()}

    if tool_name == "create_ticket":
        draft = state.ticket_draft or extract_ticket_create_draft(state.user_message)
        return {
            "title": draft["title"],
            "description": draft["description"],
            "priority": draft.get("priority", "medium"),
        }

    if tool_name == "add_ticket_comment":
        ticket_ids = state.resolved_ticket_ids or extract_ticket_ids_from_text(state.user_message)
        comment = resolve_comment_body(
            state.user_message,
            last_assistant_message=_last_assistant_message_content(state.conversation_history),
        )
        if not ticket_ids or not comment:
            return None
        return {"ticket_id": ticket_ids[0], "comment": comment}

    if tool_name == "update_ticket_status":
        ticket_ids = state.resolved_ticket_ids or extract_ticket_ids_from_text(state.user_message)
        status = _infer_status(state.user_message)
        if not ticket_ids or not status:
            return None
        return {"ticket_id": ticket_ids[0], "status": status}

    return None


def _infer_status(message: str) -> str | None:
    lowered = message.lower()
    mapping = {
        "close": "closed",
        "closed": "closed",
        "resolve": "resolved",
        "resolved": "resolved",
        "reopen": "open",
        "cancel": "cancelled",
        "in progress": "in_progress",
    }
    for key, value in mapping.items():
        if key in lowered:
            return value
    return None


def _result_from_invocation(
    tool_name: str,
    result: Any,
    *,
    fallback_arguments: dict[str, Any] | None = None,
) -> McpStepResult:
    envelope = result.envelope
    pending = None
    if result.pending_user_context:
        ctx = result.pending_user_context
        pending = PendingOperation(
            tool_name=tool_name,
            arguments=fallback_arguments or {},
            confirmation_token=ctx.get("confirmation_token"),
            summary=ctx.get("summary"),
            status=ctx.get("status", "awaiting_confirmation"),
        )
    if envelope.success:
        return McpStepResult(
            tool_name=tool_name,
            success=True,
            data=envelope.data,
            pending=pending,
        )
    error = envelope.error
    return McpStepResult(
        tool_name=tool_name,
        success=False,
        error_code=str(error.code) if error else "error",
        error_message=str(error.message) if error else "Tool request failed.",
        pending=pending,
    )


def _fallback_response(state: AssistantWorkflowState) -> str:
    if state.error_state and "unavailable" in state.error_state.lower():
        return (
            f"{state.error_state} "
            "I did not apply any ticket changes."
        )
    for step in state.mcp_results:
        if step.success and step.data and "ticket" in step.data:
            ticket = step.data["ticket"]
            return f"Latest ticket data: {ticket.get('title')} is currently {ticket.get('status')}."
    if state.rag_result and not state.rag_result.abstained:
        return state.rag_result.answer
    return "I was unable to generate a full response. Please try again."