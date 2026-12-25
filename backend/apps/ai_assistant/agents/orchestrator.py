"""Public entry point for a single assistant conversation turn."""

from __future__ import annotations

import logging
from uuid import UUID

from apps.ai_assistant.agents.schemas import (
    AssistantCitation,
    AssistantTurnResult,
    OperationOutcome,
    PendingOperationView,
)
from apps.ai_assistant.exceptions import PendingOperationNotFoundError
from apps.ai_assistant.services.confirmation import validate_pending_for_user
from apps.ai_assistant.agents.intents import AssistantIntent
from apps.ai_assistant.agents.state import AssistantWorkflowState, AuthenticatedUserContext, PendingOperation
from apps.ai_assistant.agents.workflow import AssistantWorkflow
from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.exceptions import AssistantNotEnabledError
from apps.ai_assistant.llm.service import LLMService, get_llm_service
from apps.ai_assistant.mcp.client.factory import create_mcp_tool_adapter
from apps.ai_assistant.mcp.client.inprocess import InProcessMCPTransport
from apps.ai_assistant.memory.references import extract_ticket_ids_from_text, merge_ticket_id_lists
from apps.ai_assistant.services.conversation_memory import ConversationMemoryService, get_conversation_memory_service
from apps.ai_assistant.security.trust_boundary import sanitize_user_facing_reply
from apps.ai_assistant.services.grounded_answer import GroundedAnswerService, get_grounded_answer_service
from apps.ai_assistant.models import AssistantConversation, MessageRole
from apps.users.models import User
from asgiref.sync import sync_to_async

logger = logging.getLogger("apps.ai_assistant.agents.orchestrator")

_CONFIRM_USER_MESSAGE = "Yes, I confirm this operation."
_MEMORY_PERSISTENCE_WARNING = (
    "The operation may have completed but this conversation could not be fully saved. "
    "Verify tickets in the ticket list or contact support if unsure."
)


def _ticket_refs_from_workflow(state: AssistantWorkflowState, assistant_reply: str) -> list[str]:
    """Persist ticket IDs from tool results, not only from assistant prose."""
    refs: list[str] = []
    refs.extend(extract_ticket_ids_from_text(assistant_reply))
    refs.extend(state.resolved_ticket_ids or [])
    for step in state.mcp_results:
        if not step.success or not step.data:
            continue
        ticket = step.data.get("ticket")
        if isinstance(ticket, dict) and ticket.get("id"):
            refs.append(str(ticket["id"]))
        elif step.tool_name == "add_ticket_comment" and state.resolved_ticket_ids:
            refs.append(state.resolved_ticket_ids[0])
    return merge_ticket_id_lists(refs)


def _extract_operation_outcome(state: AssistantWorkflowState) -> OperationOutcome | None:
    for step in reversed(state.mcp_results):
        if not step.success or not step.data:
            continue
        status = str(step.data.get("status", "completed"))
        if status != "completed":
            continue
        ticket = step.data.get("ticket")
        if isinstance(ticket, dict):
            return OperationOutcome(status="completed", tool_name=step.tool_name, ticket=ticket)
    return None


class SupportAssistantOrchestrator:
    """Wire memory, routing workflow, RAG, MCP, and the response LLM."""

    def __init__(
        self,
        *,
        settings: AssistantSettings | None = None,
        memory: ConversationMemoryService | None = None,
        rag: GroundedAnswerService | None = None,
        llm: LLMService | None = None,
        workflow: AssistantWorkflow | None = None,
    ) -> None:
        self._settings = settings or get_assistant_settings()
        self._llm = llm or get_llm_service(settings=self._settings)
        self._memory = memory or get_conversation_memory_service(llm_service=self._llm)
        self._rag = rag or get_grounded_answer_service(settings=self._settings)
        self._workflow = workflow or AssistantWorkflow(rag=self._rag, llm=self._llm)

    async def handle_message(
        self,
        *,
        user: User,
        message: str,
        conversation_id: UUID | None = None,
    ) -> AssistantTurnResult:
        if not self._settings.enabled and self._settings.llm_provider != "stub":
            raise AssistantNotEnabledError("Assistant is disabled.")

        conversation, memory_context = await self._memory.load_turn_context(
            user=user,
            user_message=message,
            conversation_id=conversation_id,
        )

        pending = None
        if conversation.pending_operation:
            pending = PendingOperation.model_validate(conversation.pending_operation)

        auth = AuthenticatedUserContext(
            user_id=user.id,
            email=user.email,
            is_active=user.is_active,
        )

        state = AssistantWorkflowState(
            user_message=message,
            auth=auth,
            conversation_id=conversation.id,
            conversation_summary=memory_context.summary,
            conversation_history=memory_context.recent_messages,
            referenced_ticket_ids=memory_context.referenced_ticket_ids,
            resolved_ticket_ids=memory_context.resolved_ticket_ids,
            pending_operation=pending,
            confirmation_state="awaiting" if pending else "none",
            phase="classify",
        )

        mcp = await create_mcp_tool_adapter(transport=InProcessMCPTransport())
        try:
            state = await self._workflow.run(
                state,
                conversation=conversation,
                user=user,
                mcp=mcp,
            )
        finally:
            await mcp.close()

        response = sanitize_user_facing_reply(
            state.final_response or "I could not complete your request.",
        )
        ticket_refs = _ticket_refs_from_workflow(state, response)

        await self._commit_turn_or_degrade(
            state=state,
            conversation=conversation,
            user_message=message,
            assistant_reply=response,
            user_ticket_refs=memory_context.resolved_ticket_ids,
            assistant_ticket_refs=ticket_refs,
        )

        if state.confirmation_state == "cancelled":
            await self._memory_sync_set_pending(conversation, None)

        logger.info(
            "assistant_turn_complete conversation_id=%s intent=%s outcomes=%s",
            conversation.id,
            state.intent,
            state.execution_outcomes,
        )

        await sync_to_async(conversation.refresh_from_db)()
        return self._build_turn_result(
            state=state,
            conversation=conversation,
            response=response,
        )

    async def resolve_pending_operation(
        self,
        *,
        user: User,
        conversation_id: UUID,
        approved: bool,
    ) -> AssistantTurnResult:
        if not self._settings.enabled and self._settings.llm_provider != "stub":
            raise AssistantNotEnabledError("Assistant is disabled.")

        if not approved:
            conversation = await sync_to_async(self._memory.get_conversation_for_user_or_raise)(
                user=user,
                conversation_id=conversation_id,
            )
            if not conversation.pending_operation:
                raise PendingOperationNotFoundError("No pending operation.")
            await sync_to_async(self._memory.set_pending_operation)(conversation=conversation, pending=None)
            await sync_to_async(self._memory.append_message)(
                conversation=conversation,
                role=MessageRole.ASSISTANT,
                content="Cancelled. The pending ticket operation was not applied.",
            )
            await sync_to_async(conversation.refresh_from_db)()
            return AssistantTurnResult(
                conversation_id=conversation.id,
                response="Cancelled. The pending ticket operation was not applied.",
                execution_outcomes=["confirmation_cancelled"],
            )

        from apps.ai_assistant.services.pending_claim import claim_pending_operation

        conversation, pending = await sync_to_async(claim_pending_operation)(
            user=user,
            conversation_id=conversation_id,
        )
        validate_pending_for_user(user=user, pending=pending)

        _conversation, memory_context = await self._memory.load_turn_context(
            user=user,
            user_message=_CONFIRM_USER_MESSAGE,
            conversation_id=conversation_id,
        )

        auth = AuthenticatedUserContext(
            user_id=user.id,
            email=user.email,
            is_active=user.is_active,
        )
        state = AssistantWorkflowState(
            user_message=_CONFIRM_USER_MESSAGE,
            auth=auth,
            conversation_id=conversation.id,
            conversation_summary=memory_context.summary,
            conversation_history=memory_context.recent_messages,
            referenced_ticket_ids=memory_context.referenced_ticket_ids,
            resolved_ticket_ids=memory_context.resolved_ticket_ids,
            pending_operation=pending,
            confirmation_state="confirmed",
            intent=None,
            phase="confirmation",
        )

        mcp = await create_mcp_tool_adapter(transport=InProcessMCPTransport())
        try:
            state = await self._workflow.run(
                state,
                conversation=conversation,
                user=user,
                mcp=mcp,
            )
        finally:
            await mcp.close()

        response = sanitize_user_facing_reply(
            state.final_response or "The operation could not be completed.",
        )
        await self._commit_turn_or_degrade(
            state=state,
            conversation=conversation,
            user_message=_CONFIRM_USER_MESSAGE,
            assistant_reply=response,
            user_ticket_refs=memory_context.resolved_ticket_ids,
            assistant_ticket_refs=_ticket_refs_from_workflow(state, response),
        )
        await sync_to_async(conversation.refresh_from_db)()
        return self._build_turn_result(state=state, conversation=conversation, response=response)

    async def _commit_turn_or_degrade(
        self,
        *,
        state: AssistantWorkflowState,
        conversation: AssistantConversation,
        user_message: str,
        assistant_reply: str,
        user_ticket_refs: list[str] | None,
        assistant_ticket_refs: list[str] | None = None,
    ) -> None:
        """
        Persist conversation turns; do not hide successful MCP writes if memory fails.

        Authorization and ticket mutations are already committed by services/MCP;
        callers still receive operation_outcome when history persistence fails.
        """
        completed_mcp = _extract_operation_outcome(state) is not None
        try:
            await self._memory.commit_turn(
                conversation=conversation,
                user_message=user_message,
                assistant_reply=assistant_reply,
                user_ticket_refs=user_ticket_refs,
                assistant_ticket_refs=assistant_ticket_refs,
            )
        except Exception:
            logger.exception(
                "assistant_commit_turn_failed conversation_id=%s completed_mcp=%s",
                conversation.id,
                completed_mcp,
            )
            if completed_mcp:
                state.error_state = state.error_state or _MEMORY_PERSISTENCE_WARNING
                return
            raise

    def _build_turn_result(
        self,
        *,
        state: AssistantWorkflowState,
        conversation: AssistantConversation,
        response: str,
    ) -> AssistantTurnResult:
        citations = _rag_citations_for_client(state)

        pending_view = None
        if conversation.pending_operation:
            raw = conversation.pending_operation
            pending_view = PendingOperationView(
                tool_name=str(raw.get("tool_name", "")),
                summary=raw.get("summary"),
                status=str(raw.get("status", "awaiting_confirmation")),
            )

        operation_outcome = _extract_operation_outcome(state)

        return AssistantTurnResult(
            conversation_id=conversation.id,
            response=response,
            intent=state.intent,
            execution_outcomes=state.execution_outcomes,
            error_state=state.error_state,
            citations=citations,
            pending_operation=pending_view,
            operation_outcome=operation_outcome,
        )

    async def _memory_sync_set_pending(self, conversation, pending):  # noqa: ANN001
        await sync_to_async(self._memory.set_pending_operation)(
            conversation=conversation,
            pending=pending,
        )


def _rag_citations_for_client(state: AssistantWorkflowState) -> list[AssistantCitation]:
    """
    Knowledge-base source chips for the UI.

    Ticket flows may retrieve KB chunks for internal context; only expose citations
    when the turn is primarily a grounded knowledge answer.
    """
    if not state.rag_result or not state.rag_result.citations or state.rag_result.abstained:
        return []
    if state.intent in (AssistantIntent.KNOWLEDGE_BASE, AssistantIntent.UNSUPPORTED):
        return [
            AssistantCitation(source=item.source, section=item.section)
            for item in state.rag_result.citations
        ]
    if state.intent == AssistantIntent.GENERAL_SUPPORT and state.route_plan and state.route_plan.combine_results:
        return [
            AssistantCitation(source=item.source, section=item.section)
            for item in state.rag_result.citations
        ]
    return []


def get_support_assistant_orchestrator(
    **kwargs: object,
) -> SupportAssistantOrchestrator:
    return SupportAssistantOrchestrator(**kwargs)  # type: ignore[arg-type]