"""Assistant API routes."""

from __future__ import annotations

from django.urls import URLPattern, path

from apps.ai_assistant.api.views import (
    AssistantChatView,
    AssistantConfirmationView,
    AssistantConversationDetailView,
    AssistantConversationListView,
    AssistantHealthView,
)

urlpatterns: list[URLPattern] = [
    path("assistant/health/", AssistantHealthView.as_view(), name="assistant-health"),
    path("assistant/chat/", AssistantChatView.as_view(), name="assistant-chat"),
    path(
        "assistant/conversations/",
        AssistantConversationListView.as_view(),
        name="assistant-conversation-list",
    ),
    path(
        "assistant/conversations/<uuid:conversation_id>/",
        AssistantConversationDetailView.as_view(),
        name="assistant-conversation-detail",
    ),
    path(
        "assistant/conversations/<uuid:conversation_id>/confirmation/",
        AssistantConfirmationView.as_view(),
        name="assistant-confirmation",
    ),
]