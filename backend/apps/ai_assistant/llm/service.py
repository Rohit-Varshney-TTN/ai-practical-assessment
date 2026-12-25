"""Reusable LLM service for natural-language assistant requests."""

from __future__ import annotations

from collections.abc import Sequence

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.llm.base import LLMClient, LLMMessage, LLMRequest, LLMResponse
from apps.ai_assistant.llm.factory import get_llm_client
from apps.ai_assistant.llm.validation import (
    validate_request,
    validate_response,
    validate_user_query,
)
from apps.ai_assistant.prompts.system import DEFAULT_SYSTEM_PROMPT


class LLMService:
    """
    High-level LLM API for the support assistant.

    Handles validation, system instructions, and response checks. Provider
    details remain in ``LLMClient`` implementations.
    """

    def __init__(
        self,
        *,
        settings: AssistantSettings | None = None,
        client: LLMClient | None = None,
    ) -> None:
        self._settings = settings or get_assistant_settings()
        self._client = client or get_llm_client(self._settings)

    async def complete_user_query(
        self,
        *,
        user_query: str,
        conversation: Sequence[LLMMessage] | None = None,
        system_instruction: str | None = None,
        temperature: float | None = None,
        max_output_tokens: int | None = None,
    ) -> LLMResponse:
        """Answer a natural-language user query with optional prior turns."""
        normalized_query = validate_user_query(user_query)
        messages: list[LLMMessage] = [
            LLMMessage(role="system", content=system_instruction or DEFAULT_SYSTEM_PROMPT),
        ]
        if conversation:
            messages.extend(conversation)
        messages.append(LLMMessage(role="user", content=normalized_query))

        request = LLMRequest(
            messages=messages,
            temperature=temperature if temperature is not None else 0.2,
            max_output_tokens=max_output_tokens,
        )
        return await self.complete(request)

    async def complete(self, request: LLMRequest) -> LLMResponse:
        """Run a structured multi-turn completion."""
        validate_request(request)
        response = await self._client.acomplete(request)
        return validate_response(response)


def get_llm_service(
    *,
    settings: AssistantSettings | None = None,
    client: LLMClient | None = None,
) -> LLMService:
    """Dependency injection factory for ``LLMService``."""
    return LLMService(settings=settings, client=client)