"""Application service for assistant HTTP/API operations."""

from __future__ import annotations

import logging
from uuid import UUID

from apps.ai_assistant.agents.orchestrator import SupportAssistantOrchestrator, get_support_assistant_orchestrator
from apps.ai_assistant.agents.schemas import AssistantTurnResult
from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.exceptions import AssistantNotEnabledError, ConversationNotFoundError
from apps.ai_assistant.models import AssistantConversation, AssistantMessage
from apps.ai_assistant.selectors.conversation import (
    get_conversation_for_user,
    list_active_conversations_for_user,
    list_recent_messages,
)
from apps.ai_assistant.services.conversation_memory import get_conversation_memory_service
from apps.users.models import User

logger = logging.getLogger("apps.ai_assistant.services.chat")


class AssistantChatService:
    def __init__(
        self,
        *,
        settings: AssistantSettings | None = None,
        orchestrator: SupportAssistantOrchestrator | None = None,
    ) -> None:
        self._settings = settings or get_assistant_settings()
        self._orchestrator = orchestrator

    def _get_orchestrator(self) -> SupportAssistantOrchestrator:
        """Build orchestrator lazily so disabled assistant returns 503, not 500."""
        if self._orchestrator is None:
            self._orchestrator = get_support_assistant_orchestrator(settings=self._settings)
        return self._orchestrator

    def ensure_available(self) -> None:
        if not self._settings.enabled and self._settings.llm_provider != "stub":
            raise AssistantNotEnabledError("Assistant is disabled.")

    async def send_message(
        self,
        *,
        user: User,
        message: str,
        conversation_id: UUID | None = None,
    ) -> AssistantTurnResult:
        self.ensure_available()
        return await self._get_orchestrator().handle_message(
            user=user,
            message=message,
            conversation_id=conversation_id,
        )

    async def resolve_pending_operation(
        self,
        *,
        user: User,
        conversation_id: UUID,
        approved: bool,
    ) -> AssistantTurnResult:
        self.ensure_available()
        return await self._get_orchestrator().resolve_pending_operation(
            user=user,
            conversation_id=conversation_id,
            approved=approved,
        )

    def list_conversations(self, *, user: User) -> list[AssistantConversation]:
        return list(list_active_conversations_for_user(user=user))

    def get_conversation_detail(
        self,
        *,
        user: User,
        conversation_id: UUID,
    ) -> tuple[AssistantConversation, list[AssistantMessage]]:
        conversation = get_conversation_for_user(user=user, conversation_id=conversation_id)
        if conversation is None:
            raise ConversationNotFoundError(f"Conversation {conversation_id} not found.")
        messages = list_recent_messages(conversation=conversation, limit=200)
        return conversation, messages

    def delete_conversation(self, *, user: User, conversation_id: UUID) -> None:
        get_conversation_memory_service().delete_conversation(user=user, conversation_id=conversation_id)


def get_assistant_chat_service() -> AssistantChatService:
    return AssistantChatService()