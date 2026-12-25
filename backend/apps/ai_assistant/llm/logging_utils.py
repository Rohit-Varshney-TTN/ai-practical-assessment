"""Structured logging helpers for LLM calls (no secrets or message bodies)."""

from __future__ import annotations

import logging
import time
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from typing import Any

logger = logging.getLogger("apps.ai_assistant.llm")


@asynccontextmanager
async def log_llm_request(
    *,
    provider: str,
    model: str,
    message_count: int,
) -> AsyncIterator[dict[str, Any]]:
    """Log LLM request lifecycle metadata only."""
    started = time.perf_counter()
    context: dict[str, Any] = {"success": False}
    logger.info(
        "llm_request_started provider=%s model=%s message_count=%s",
        provider,
        model,
        message_count,
    )
    try:
        yield context
        context["success"] = True
    except Exception:
        logger.warning(
            "llm_request_failed provider=%s model=%s duration_ms=%s",
            provider,
            model,
            _duration_ms(started),
            exc_info=True,
        )
        raise
    else:
        logger.info(
            "llm_request_completed provider=%s model=%s duration_ms=%s finish_reason=%s",
            provider,
            model,
            _duration_ms(started),
            context.get("finish_reason"),
        )


def _duration_ms(started: float) -> int:
    return int((time.perf_counter() - started) * 1000)