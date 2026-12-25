"""Structured audit logging for assistant operations (no message bodies or secrets)."""

from __future__ import annotations

import logging
from uuid import UUID

logger = logging.getLogger("apps.ai_assistant.audit")


def log_assistant_chat(
    *,
    user_id: UUID,
    conversation_id: UUID,
    intent: str | None,
    outcomes: list[str],
    had_pending: bool,
) -> None:
    logger.info(
        "assistant_chat user_id=%s conversation_id=%s intent=%s outcomes=%s had_pending=%s",
        user_id,
        conversation_id,
        intent or "unknown",
        ",".join(outcomes) if outcomes else "none",
        had_pending,
    )


def log_assistant_confirmation(
    *,
    user_id: UUID,
    conversation_id: UUID,
    decision: str,
    tool_name: str | None,
    success: bool,
) -> None:
    logger.info(
        "assistant_confirmation user_id=%s conversation_id=%s decision=%s tool=%s success=%s",
        user_id,
        conversation_id,
        decision,
        tool_name or "none",
        success,
    )


def log_mcp_tool_invocation(
    *,
    user_id: UUID,
    tool_name: str,
    success: bool,
    error_code: str | None = None,
) -> None:
    logger.info(
        "assistant_mcp_invoke user_id=%s tool=%s success=%s error_code=%s",
        user_id,
        tool_name,
        success,
        error_code or "none",
    )