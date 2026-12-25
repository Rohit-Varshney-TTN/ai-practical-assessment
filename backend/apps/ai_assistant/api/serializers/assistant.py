"""DRF serializers for assistant endpoints."""

from __future__ import annotations

from rest_framework import serializers

from apps.ai_assistant.constants import ASSISTANT_MESSAGE_MAX_LENGTH


class AssistantChatRequestSerializer(serializers.Serializer):
    message = serializers.CharField(
        min_length=1,
        max_length=ASSISTANT_MESSAGE_MAX_LENGTH,
        trim_whitespace=True,
        allow_blank=False,
    )
    conversation_id = serializers.UUIDField(required=False, allow_null=True)


class AssistantConfirmationSerializer(serializers.Serializer):
    decision = serializers.ChoiceField(choices=("approve", "reject"))