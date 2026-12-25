"""Construct LLM clients from assistant settings."""

from __future__ import annotations

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.exceptions import AssistantConfigurationError, AssistantNotEnabledError
from apps.ai_assistant.llm.base import LLMClient
from apps.ai_assistant.llm.providers import (
    PROVIDER_GEMINI,
    PROVIDER_STUB,
    SUPPORTED_LLM_PROVIDERS,
    normalize_provider,
)
from apps.ai_assistant.llm.stub import StubLLMClient


def get_llm_client(settings: AssistantSettings | None = None) -> LLMClient:
    """
    Return an LLM client for the configured provider.

    Gemini (Google AI Studio) is the default production provider. Use
    ``ASSISTANT_LLM_PROVIDER=stub`` for local/tests without network access.
    """
    resolved = settings or get_assistant_settings()
    provider = normalize_provider(resolved.llm_provider)
    if not resolved.enabled:
        if provider == PROVIDER_STUB:
            return StubLLMClient(settings=resolved)
        raise AssistantNotEnabledError("Assistant is disabled.")
    if provider not in SUPPORTED_LLM_PROVIDERS:
        raise AssistantConfigurationError(
            f"Unsupported LLM provider {resolved.llm_provider!r}. "
            f"Use one of: {', '.join(sorted(SUPPORTED_LLM_PROVIDERS))}.",
        )

    if provider == PROVIDER_STUB:
        return StubLLMClient(settings=resolved)
    if provider == PROVIDER_GEMINI:
        from apps.ai_assistant.llm.gemini_client import GeminiLLMClient

        resolved.require_llm_credentials()
        return GeminiLLMClient(settings=resolved)

    raise AssistantConfigurationError(f"Unsupported LLM provider {provider!r}.")