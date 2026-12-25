"""Map provider SDK errors to assistant domain exceptions."""

from __future__ import annotations

import asyncio
import re

from apps.ai_assistant.exceptions import (
    LLMRateLimitError,
    LLMRequestTimeoutError,
    LLMUnavailableError,
)


def map_provider_exception(exc: BaseException) -> Exception:
    """
    Convert a provider-specific exception into an assistant LLM error.

    Raw provider messages are not propagated to callers or end users.
    """
    if isinstance(exc, asyncio.TimeoutError | TimeoutError):
        return LLMRequestTimeoutError("LLM request timed out.")

    status = _extract_status_code(exc)
    if status == 429:
        return LLMRateLimitError("LLM rate limit exceeded.")
    if status in {401, 403}:
        return LLMUnavailableError("LLM authentication failed.")
    if status is not None and status >= 500:
        return LLMUnavailableError("LLM upstream service error.")

    message = str(exc).lower()
    if "rate" in message and "limit" in message:
        return LLMRateLimitError("LLM rate limit exceeded.")
    if "timeout" in message or "timed out" in message:
        return LLMRequestTimeoutError("LLM request timed out.")
    if "api key" in message or "unauthorized" in message or "permission" in message:
        return LLMUnavailableError("LLM authentication failed.")
    if "unavailable" in message or "503" in message:
        return LLMUnavailableError("LLM upstream service error.")

    return LLMUnavailableError("LLM request failed.")


def _extract_status_code(exc: BaseException) -> int | None:
    for attr in ("status_code", "code", "status"):
        value = getattr(exc, attr, None)
        if isinstance(value, int):
            return value
    match = re.search(r"\b(\d{3})\b", str(exc))
    if match:
        return int(match.group(1))
    return None