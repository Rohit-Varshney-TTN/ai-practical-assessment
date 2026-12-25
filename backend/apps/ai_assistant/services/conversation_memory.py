"""Conversation memory write path and agent context assembly."""

from __future__ import annotations

import logging
from datetime import timedelta
from uuid import UUID

from asgiref.sync import sync_to_async
from django.db import transaction
from django.db.models import Max
from django.utils import timezone

from apps.ai_assistant.constants import ASSISTANT_MESSAGE_MAX_LENGTH
from apps.ai_assistant.exceptions import ConversationNotFoundError, LLMInvalidRequestError
from apps.ai_assistant.llm.base import LLMMessage
from apps.ai_assistant.llm.service import LLMService, get_llm_service
from apps.ai_assistant.llm.validation import validate_user_query
from apps.ai_assistant.memory.references import merge_ticket_id_lists, resolve_ticket_context
from apps.ai_assistant.memory.schemas import AgentMemoryContext, ConversationSummarySnapshot
from apps.ai_assistant.memory.settings import MemorySettings, get_memory_settings
from apps.ai_assistant.memory.summarization import summarize_messages
from apps.ai_assistant.models import (
    AssistantConversation,
    AssistantConversationSummary,
    AssistantMessage,
    ConversationStatus,
    MessageRole,
)
from apps.ai_assistant.selectors.conversation import (
    get_conversation_for_user,
    get_conversation_summary,
    get_last_message,
    get_message_count,
    list_recent_messages,
)
from apps.users.models import User

logger = logging.getLogger("apps.ai_assistant.services.conversation_memory")

_RECENT_WINDOW_AFTER_SUMMARY = 12


class ConversationMemoryService:
    """Persist turns, summarize long threads, and build agent context."""

    def __init__(
        self,
        *,
        memory_settings: MemorySettings | None = None,
        llm_service: LLMService | None = None,
    ) -> None:
        self._memory = memory_settings or get_memory_settings()
        self._llm = llm_service or get_llm_service()

    @transaction.atomic
    def create_conversation(self, *, user: User, title: str = "") -> AssistantConversation:
        return AssistantConversation.objects.create(
            user=user,
            title=title.strip()[:200],
            status=ConversationStatus.ACTIVE,
        )

    def get_conversation_for_user_or_raise(
        self,
        *,
        user: User,
        conversation_id: UUID,
    ) -> AssistantConversation:
        conversation = get_conversation_for_user(user=user, conversation_id=conversation_id)
        if conversation is None:
            raise ConversationNotFoundError(f"Conversation {conversation_id} not found.")
        return conversation

    @transaction.atomic
    def append_message(
        self,
        *,
        conversation: AssistantConversation,
        role: MessageRole,
        content: str,
        referenced_ticket_ids: list[str] | None = None,
    ) -> AssistantMessage:
        normalized = content.strip()
        if not normalized:
            raise LLMInvalidRequestError("Message content must not be empty.")
        if len(normalized) > ASSISTANT_MESSAGE_MAX_LENGTH:
            normalized = normalized[:ASSISTANT_MESSAGE_MAX_LENGTH]

        ticket_refs = referenced_ticket_ids or []
        next_sequence = self._next_sequence(conversation)

        message = AssistantMessage.objects.create(
            conversation=conversation,
            role=role,
            content=normalized,
            sequence=next_sequence,
            referenced_ticket_ids=ticket_refs,
        )
        if ticket_refs:
            conversation.referenced_ticket_ids = merge_ticket_id_lists(
                list(conversation.referenced_ticket_ids or []),
                ticket_refs,
            )
            conversation.save(update_fields=["referenced_ticket_ids", "updated_at"])
        else:
            conversation.save(update_fields=["updated_at"])
        return message

    def resolve_conversation(
        self,
        *,
        user: User,
        conversation_id: UUID | None,
    ) -> AssistantConversation:
        return self._resolve_conversation(user=user, conversation_id=conversation_id)

    async def load_turn_context(
        self,
        *,
        user: User,
        user_message: str,
        conversation_id: UUID | None = None,
    ) -> tuple[AssistantConversation, AgentMemoryContext]:
        """Build memory context without persisting the new user message yet."""
        normalized = validate_user_query(user_message)
        conversation = await sync_to_async(self._resolve_conversation)(
            user=user,
            conversation_id=conversation_id,
        )
        last_message = await sync_to_async(get_last_message)(conversation=conversation)
        resolved = resolve_ticket_context(
            user_message=normalized,
            conversation_ticket_ids=list(conversation.referenced_ticket_ids or []),
            last_message_ticket_ids=list(last_message.referenced_ticket_ids or [])
            if last_message
            else None,
        )
        context = await sync_to_async(self.build_agent_context)(
            conversation=conversation,
            user_message=normalized,
            resolved_ticket_ids=resolved,
        )
        return conversation, context

    async def commit_turn(
        self,
        *,
        conversation: AssistantConversation,
        user_message: str,
        assistant_reply: str,
        user_ticket_refs: list[str] | None = None,
        assistant_ticket_refs: list[str] | None = None,
    ) -> None:
        """Persist the user and assistant messages after the workflow completes."""
        await sync_to_async(self._commit_turn_sync)(
            conversation=conversation,
            user_message=user_message,
            assistant_reply=assistant_reply,
            user_ticket_refs=user_ticket_refs,
            assistant_ticket_refs=assistant_ticket_refs,
        )
        await self._maybe_summarize(conversation=conversation)

    @transaction.atomic
    def _commit_turn_sync(
        self,
        *,
        conversation: AssistantConversation,
        user_message: str,
        assistant_reply: str,
        user_ticket_refs: list[str] | None = None,
        assistant_ticket_refs: list[str] | None = None,
    ) -> None:
        """Persist user + assistant messages in a single database transaction."""
        normalized = validate_user_query(user_message)
        self.append_message(
            conversation=conversation,
            role=MessageRole.USER,
            content=normalized,
            referenced_ticket_ids=user_ticket_refs,
        )
        self.append_message(
            conversation=conversation,
            role=MessageRole.ASSISTANT,
            content=assistant_reply,
            referenced_ticket_ids=assistant_ticket_refs,
        )

    @transaction.atomic
    def set_pending_operation(
        self,
        *,
        conversation: AssistantConversation,
        pending: dict | None,
    ) -> None:
        conversation.pending_operation = pending
        conversation.save(update_fields=["pending_operation", "updated_at"])

    async def prepare_user_turn(
        self,
        *,
        user: User,
        user_message: str,
        conversation_id: UUID | None = None,
    ) -> AgentMemoryContext:
        """
        Resolve conversation, persist the user message, optionally summarize,
        and return memory context for the agent.
        """
        normalized = validate_user_query(user_message)
        conversation = await sync_to_async(self._resolve_conversation)(
            user=user,
            conversation_id=conversation_id,
        )

        last_message = await sync_to_async(get_last_message)(conversation=conversation)
        resolved = resolve_ticket_context(
            user_message=normalized,
            conversation_ticket_ids=list(conversation.referenced_ticket_ids or []),
            last_message_ticket_ids=list(last_message.referenced_ticket_ids or [])
            if last_message
            else None,
        )

        await sync_to_async(self.append_message)(
            conversation=conversation,
            role=MessageRole.USER,
            content=normalized,
            referenced_ticket_ids=resolved,
        )

        await self._maybe_summarize(conversation=conversation)
        return await sync_to_async(self.build_agent_context)(
            conversation=conversation,
            user_message=normalized,
            resolved_ticket_ids=resolved,
        )

    def build_agent_context(
        self,
        *,
        conversation: AssistantConversation,
        user_message: str,
        resolved_ticket_ids: list[str] | None = None,
    ) -> AgentMemoryContext:
        summary_model = self._load_summary_snapshot(conversation)
        recent_db_messages = list_recent_messages(
            conversation=conversation,
            limit=self._memory.max_messages,
        )
        recent_llm = [
            LLMMessage(role=message.role, content=message.content)
            for message in recent_db_messages
            if message.role in {MessageRole.USER, MessageRole.ASSISTANT}
        ]

        resolved = resolved_ticket_ids or resolve_ticket_context(
            user_message=user_message,
            conversation_ticket_ids=list(conversation.referenced_ticket_ids or []),
        )

        return AgentMemoryContext(
            conversation_id=conversation.id,
            user_message=user_message,
            summary=summary_model,
            recent_messages=recent_llm,
            referenced_ticket_ids=list(conversation.referenced_ticket_ids or []),
            resolved_ticket_ids=resolved,
        )

    @transaction.atomic
    def record_assistant_reply(
        self,
        *,
        conversation: AssistantConversation,
        content: str,
        referenced_ticket_ids: list[str] | None = None,
    ) -> AssistantMessage:
        return self.append_message(
            conversation=conversation,
            role=MessageRole.ASSISTANT,
            content=content,
            referenced_ticket_ids=referenced_ticket_ids,
        )

    @transaction.atomic
    def delete_conversation(self, *, user: User, conversation_id: UUID) -> None:
        conversation = self.get_conversation_for_user_or_raise(user=user, conversation_id=conversation_id)
        conversation.delete()

    @transaction.atomic
    def purge_conversations_older_than(self, *, days: int) -> int:
        if days <= 0:
            return 0
        cutoff = timezone.now() - timedelta(days=days)
        deleted, _ = AssistantConversation.objects.filter(updated_at__lt=cutoff).delete()
        logger.info("assistant_memory_purged count=%s older_than_days=%s", deleted, days)
        return deleted

    def _resolve_conversation(
        self,
        *,
        user: User,
        conversation_id: UUID | None,
    ) -> AssistantConversation:
        if conversation_id is not None:
            return self.get_conversation_for_user_or_raise(user=user, conversation_id=conversation_id)
        active = (
            AssistantConversation.objects.filter(user=user, status=ConversationStatus.ACTIVE)
            .order_by("-updated_at")
            .first()
        )
        if active is not None:
            return active
        return self.create_conversation(user=user)

    def _next_sequence(self, conversation: AssistantConversation) -> int:
        current = (
            AssistantMessage.objects.filter(conversation=conversation)
            .aggregate(max_seq=Max("sequence"))
            .get("max_seq")
        )
        if current is None:
            return 1
        return int(current) + 1

    def _load_summary_snapshot(
        self,
        conversation: AssistantConversation,
    ) -> ConversationSummarySnapshot | None:
        summary = get_conversation_summary(conversation=conversation)
        if summary is None:
            return None

        max_sequence = (
            AssistantMessage.objects.filter(conversation=conversation)
            .aggregate(max_seq=Max("sequence"))
            .get("max_seq")
        )
        max_seq = int(max_sequence or 0)
        through = summary.summarizes_through_sequence
        if through > max_seq:
            logger.warning(
                "assistant_memory_summary_sequence_drift conversation_id=%s through=%s max=%s",
                conversation.id,
                through,
                max_seq,
            )
            through = max_seq

        if not summary.body.strip():
            return None

        return ConversationSummarySnapshot(
            body=summary.body,
            structured=dict(summary.structured or {}),
            summarizes_through_sequence=through,
        )

    async def _maybe_summarize(self, *, conversation: AssistantConversation) -> None:
        if not self._memory.summary_enabled:
            return

        plan = await sync_to_async(self._summarization_plan)(conversation=conversation)
        if plan is None:
            return

        existing, through_sequence, messages, previous_body = plan
        body, structured = await summarize_messages(
            conversation=conversation,
            messages_to_summarize=messages,
            through_sequence=through_sequence,
            previous_summary_body=previous_body,
            llm_service=self._llm,
            memory_settings=self._memory,
        )

        merged_ticket_ids = merge_ticket_id_lists(
            list(conversation.referenced_ticket_ids or []),
            list(structured.get("ticket_ids", [])),
        )

        await sync_to_async(self._persist_summary)(
            conversation=conversation,
            existing=existing,
            body=body,
            structured=structured,
            through_sequence=through_sequence,
            merged_ticket_ids=merged_ticket_ids,
        )

    def _summarization_plan(
        self,
        *,
        conversation: AssistantConversation,
    ) -> tuple[
        AssistantConversationSummary | None,
        int,
        list[AssistantMessage],
        str | None,
    ] | None:
        """Sync ORM reads to decide whether summarization should run."""
        total = get_message_count(conversation=conversation)
        if total < self._memory.summary_threshold_messages:
            return None

        keep_recent = min(
            _RECENT_WINDOW_AFTER_SUMMARY,
            self._memory.max_messages,
            max(total - 1, 1),
        )
        through_sequence = total - keep_recent
        if through_sequence < 1:
            return None

        existing = get_conversation_summary(conversation=conversation)
        if existing and existing.summarizes_through_sequence >= through_sequence:
            return None

        messages = list(
            AssistantMessage.objects.filter(
                conversation=conversation,
                sequence__lte=through_sequence,
            ).order_by("sequence"),
        )
        previous_body = existing.body if existing else None
        return existing, through_sequence, messages, previous_body

    @transaction.atomic
    def _persist_summary(
        self,
        *,
        conversation: AssistantConversation,
        existing: AssistantConversationSummary | None,
        body: str,
        structured: dict,
        through_sequence: int,
        merged_ticket_ids: list[str],
    ) -> None:
        conversation.referenced_ticket_ids = merged_ticket_ids
        conversation.save(update_fields=["referenced_ticket_ids", "updated_at"])
        if existing:
            existing.body = body
            existing.structured = structured
            existing.summarizes_through_sequence = through_sequence
            existing.save(
                update_fields=["body", "structured", "summarizes_through_sequence", "updated_at"],
            )
        else:
            AssistantConversationSummary.objects.create(
                conversation=conversation,
                body=body,
                structured=structured,
                summarizes_through_sequence=through_sequence,
            )


def get_conversation_memory_service(
    *,
    memory_settings: MemorySettings | None = None,
    llm_service: LLMService | None = None,
) -> ConversationMemoryService:
    return ConversationMemoryService(memory_settings=memory_settings, llm_service=llm_service)