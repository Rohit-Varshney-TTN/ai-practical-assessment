"""Persistent conversation memory (separate from RAG and ticket tables)."""

from __future__ import annotations

from django.conf import settings
from django.db import models

from apps.ai_assistant.constants import (
    ASSISTANT_CONVERSATION_TITLE_MAX_LENGTH,
    ASSISTANT_MESSAGE_MAX_LENGTH,
    ASSISTANT_SUMMARY_MAX_LENGTH,
)
from apps.core.models import BaseModel


class ConversationStatus(models.TextChoices):
    ACTIVE = "active", "Active"
    ARCHIVED = "archived", "Archived"


class MessageRole(models.TextChoices):
    USER = "user", "User"
    ASSISTANT = "assistant", "Assistant"
    SYSTEM = "system", "System"


class AssistantConversation(BaseModel):
    """A support chat thread owned by a single authenticated user."""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="assistant_conversations",
        db_column="user_id",
    )
    title = models.CharField(
        max_length=ASSISTANT_CONVERSATION_TITLE_MAX_LENGTH,
        blank=True,
        default="",
    )
    status = models.CharField(
        max_length=20,
        choices=ConversationStatus.choices,
        default=ConversationStatus.ACTIVE,
        db_index=True,
    )
    referenced_ticket_ids = models.JSONField(
        default=list,
        blank=True,
        help_text="Ticket UUID strings mentioned during this conversation.",
    )
    pending_operation = models.JSONField(
        null=True,
        blank=True,
        default=None,
        help_text="Awaiting user confirmation before executing a consequential MCP tool.",
    )

    class Meta:
        db_table = "assistant_conversations"
        ordering = ["-updated_at"]
        indexes = [
            models.Index(fields=["user", "-updated_at"], name="idx_asst_conv_user_upd"),
            models.Index(fields=["status"], name="idx_asst_conv_status"),
        ]

    def __str__(self) -> str:
        return f"AssistantConversation({self.id}, user={self.user_id})"


class AssistantMessage(BaseModel):
    """Single turn in a conversation."""

    conversation = models.ForeignKey(
        AssistantConversation,
        on_delete=models.CASCADE,
        related_name="messages",
        db_column="conversation_id",
    )
    role = models.CharField(max_length=20, choices=MessageRole.choices)
    content = models.TextField(max_length=ASSISTANT_MESSAGE_MAX_LENGTH)
    sequence = models.PositiveIntegerField()
    referenced_ticket_ids = models.JSONField(
        default=list,
        blank=True,
        help_text="Ticket UUID strings referenced in this message.",
    )

    class Meta:
        db_table = "assistant_messages"
        ordering = ["sequence"]
        constraints = [
            models.UniqueConstraint(
                fields=["conversation", "sequence"],
                name="uq_asst_msg_conv_sequence",
            ),
        ]
        indexes = [
            models.Index(fields=["conversation", "sequence"], name="idx_asst_msg_conv_seq"),
        ]

    def __str__(self) -> str:
        return f"AssistantMessage(conv={self.conversation_id}, seq={self.sequence})"


class AssistantConversationSummary(BaseModel):
    """Rolling summary of older turns (live messages remain authoritative for recent window)."""

    conversation = models.OneToOneField(
        AssistantConversation,
        on_delete=models.CASCADE,
        related_name="summary",
        db_column="conversation_id",
    )
    body = models.TextField(max_length=ASSISTANT_SUMMARY_MAX_LENGTH)
    structured = models.JSONField(
        default=dict,
        blank=True,
        help_text="Machine-readable fields: ticket_ids, pending_actions, open_questions, etc.",
    )
    summarizes_through_sequence = models.PositiveIntegerField(
        help_text="Inclusive sequence number covered by this summary.",
    )

    class Meta:
        db_table = "assistant_conversation_summaries"