"""Read-only conversation memory queries."""

from __future__ import annotations

from uuid import UUID

from django.db.models import QuerySet

from apps.ai_assistant.models import (
    AssistantConversation,
    AssistantConversationSummary,
    AssistantMessage,
    ConversationStatus,
)
from apps.users.models import User


def list_active_conversations_for_user(*, user: User) -> QuerySet[AssistantConversation]:
    return (
        AssistantConversation.objects.filter(user=user, status=ConversationStatus.ACTIVE)
        .order_by("-updated_at")
    )


def get_conversation_for_user(
    *,
    user: User,
    conversation_id: UUID,
) -> AssistantConversation | None:
    """Return the conversation when it belongs to ``user`` (else ``None``)."""
    return AssistantConversation.objects.filter(pk=conversation_id, user=user).first()


def get_conversation_summary(
    *,
    conversation: AssistantConversation,
) -> AssistantConversationSummary | None:
    try:
        return conversation.summary
    except AssistantConversationSummary.DoesNotExist:
        return None


def list_recent_messages(
    *,
    conversation: AssistantConversation,
    limit: int,
) -> list[AssistantMessage]:
    if limit <= 0:
        return []
    queryset = (
        AssistantMessage.objects.filter(conversation=conversation)
        .order_by("-sequence")[:limit]
    )
    return list(reversed(list(queryset)))


def get_message_count(*, conversation: AssistantConversation) -> int:
    return AssistantMessage.objects.filter(conversation=conversation).count()


def get_last_message(*, conversation: AssistantConversation) -> AssistantMessage | None:
    return (
        AssistantMessage.objects.filter(conversation=conversation)
        .order_by("-sequence")
        .first()
    )