"""Atomic claim of pending operations to prevent duplicate execution."""

from __future__ import annotations

from uuid import UUID

from django.db import transaction

from apps.ai_assistant.agents.state import PendingOperation
from apps.ai_assistant.exceptions import ConversationNotFoundError, PendingOperationNotFoundError
from apps.ai_assistant.models import AssistantConversation
from apps.users.models import User


@transaction.atomic
def claim_pending_operation(
    *,
    user: User,
    conversation_id: UUID,
) -> tuple[AssistantConversation, PendingOperation]:
    """
    Load and clear ``pending_operation`` under row lock.

    Only one approve request can succeed; subsequent calls see no pending op.
    """
    try:
        conversation = (
            AssistantConversation.objects.select_for_update()
            .filter(pk=conversation_id, user=user)
            .get()
        )
    except AssistantConversation.DoesNotExist as exc:
        raise ConversationNotFoundError(f"Conversation {conversation_id} not found.") from exc

    if not conversation.pending_operation:
        raise PendingOperationNotFoundError("No pending operation.")

    pending = PendingOperation.model_validate(conversation.pending_operation)
    conversation.pending_operation = None
    conversation.save(update_fields=["pending_operation", "updated_at"])
    return conversation, pending