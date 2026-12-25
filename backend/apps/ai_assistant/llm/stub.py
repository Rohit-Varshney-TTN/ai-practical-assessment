"""Placeholder LLM client for scaffolding and tests."""

from __future__ import annotations

from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.llm.base import LLMClient, LLMRequest, LLMResponse


class StubLLMClient:
    """Returns a deterministic stub response until a real provider is wired."""

    def __init__(self, *, settings: AssistantSettings) -> None:
        self._settings = settings

    async def acomplete(self, request: LLMRequest) -> LLMResponse:
        last_user = next(
            (message.content for message in reversed(request.messages) if message.role == "user"),
            "",
        )
        model = request.model or self._settings.llm_model
        return LLMResponse(
            content=f"[assistant stub] Received: {last_user[:200]}",
            model=model,
            finish_reason="stop",
        )