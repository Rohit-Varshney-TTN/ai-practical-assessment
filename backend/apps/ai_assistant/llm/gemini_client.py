"""Google Gemini client via the official ``google-genai`` SDK (Google AI Studio)."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from google import genai
from google.genai import types

from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.exceptions import LLMInvalidResponseError, LLMProviderError
from apps.ai_assistant.llm.base import LLMMessage, LLMRequest, LLMResponse
from apps.ai_assistant.llm.logging_utils import log_llm_request
from apps.ai_assistant.llm.mapping import map_provider_exception
from apps.ai_assistant.llm.providers import PROVIDER_GEMINI

logger = logging.getLogger("apps.ai_assistant.llm.gemini")


class GeminiLLMClient:
    """Async Gemini chat completions with retries for transient failures."""

    def __init__(
        self,
        *,
        settings: AssistantSettings,
        client: genai.Client | None = None,
    ) -> None:
        settings.require_llm_credentials()
        api_key = settings.llm_api_key.get_secret_value()  # type: ignore[union-attr]
        self._settings = settings
        self._client = client or genai.Client(api_key=api_key)

    async def acomplete(self, request: LLMRequest) -> LLMResponse:
        model = request.model or self._settings.llm_model
        max_attempts = self._settings.llm_max_retries + 1

        async with log_llm_request(
            provider=PROVIDER_GEMINI,
            model=model,
            message_count=len(request.messages),
        ) as log_context:
            last_error: Exception | None = None
            for attempt in range(max_attempts):
                try:
                    response = await self._invoke_once(request, model=model)
                    log_context["finish_reason"] = response.finish_reason
                    return response
                except LLMProviderError:
                    raise
                except Exception as exc:
                    mapped = map_provider_exception(exc)
                    last_error = mapped
                    if attempt < max_attempts - 1 and _should_retry_exception(exc, mapped):
                        delay = self._settings.llm_retry_backoff_seconds * (2**attempt)
                        logger.info(
                            "llm_retry scheduled provider=gemini attempt=%s delay_seconds=%s",
                            attempt + 1,
                            delay,
                        )
                        await asyncio.sleep(delay)
                        continue
                    raise mapped from exc
            if last_error:
                raise last_error
            raise LLMInvalidResponseError("LLM returned no result.")

    async def _invoke_once(self, request: LLMRequest, *, model: str) -> LLMResponse:
        system_instruction, contents = _to_gemini_contents(request.messages)
        config_kwargs: dict[str, Any] = {
            "temperature": request.temperature,
        }
        if system_instruction:
            config_kwargs["system_instruction"] = system_instruction
        if request.max_output_tokens is not None:
            config_kwargs["max_output_tokens"] = request.max_output_tokens

        raw = await asyncio.wait_for(
            self._client.aio.models.generate_content(
                model=model,
                contents=contents,
                config=types.GenerateContentConfig(**config_kwargs),
            ),
            timeout=self._settings.llm_timeout_seconds,
        )

        text = _extract_text(raw)
        finish_reason = _extract_finish_reason(raw)
        return LLMResponse(content=text, model=model, finish_reason=finish_reason)


def _should_retry_exception(raw: BaseException, mapped: Exception) -> bool:
    from apps.ai_assistant.exceptions import LLMRateLimitError, LLMUnavailableError
    from apps.ai_assistant.llm.mapping import _extract_status_code

    if isinstance(mapped, LLMRateLimitError):
        return True
    if isinstance(mapped, LLMUnavailableError):
        status = _extract_status_code(raw)
        return status is None or status >= 500
    return False


def _to_gemini_contents(
    messages: list[LLMMessage],
) -> tuple[str | None, list[types.Content]]:
    system_parts: list[str] = []
    contents: list[types.Content] = []

    for message in messages:
        text = message.content.strip()
        if not text:
            continue
        if message.role == "system":
            system_parts.append(text)
            continue
        role = "model" if message.role == "assistant" else "user"
        if message.role == "tool":
            text = f"[tool result]\n{text}"
        contents.append(
            types.Content(role=role, parts=[types.Part(text=text)]),
        )

    system_instruction = "\n\n".join(system_parts) if system_parts else None
    return system_instruction, contents


def _extract_text(raw: Any) -> str:
    text = getattr(raw, "text", None)
    if isinstance(text, str) and text.strip():
        return text

    candidates = getattr(raw, "candidates", None) or []
    for candidate in candidates:
        content = getattr(candidate, "content", None)
        parts = getattr(content, "parts", None) or []
        collected: list[str] = []
        for part in parts:
            part_text = getattr(part, "text", None)
            if isinstance(part_text, str) and part_text.strip():
                collected.append(part_text)
        if collected:
            return "\n".join(collected)

    raise LLMInvalidResponseError("Gemini response contained no text.")


def _extract_finish_reason(raw: Any) -> str | None:
    candidates = getattr(raw, "candidates", None) or []
    if not candidates:
        return None
    reason = getattr(candidates[0], "finish_reason", None)
    return str(reason) if reason is not None else None