"""Summarize long conversations via the LLM service."""

from __future__ import annotations

import logging
from typing import Any

from apps.ai_assistant.llm.base import LLMMessage, LLMRequest
from apps.ai_assistant.llm.service import LLMService
from apps.ai_assistant.memory.references import extract_ticket_ids_from_text, merge_ticket_id_lists
from apps.ai_assistant.memory.settings import MemorySettings
from apps.ai_assistant.models import AssistantConversation, AssistantMessage
from apps.ai_assistant.prompts.memory import MEMORY_SUMMARY_SYSTEM_PROMPT, build_summary_user_prompt

logger = logging.getLogger("apps.ai_assistant.memory.summarization")


def format_transcript(messages: list[AssistantMessage]) -> str:
    lines: list[str] = []
    for message in messages:
        lines.append(f"[{message.role}] (seq={message.sequence}): {message.content}")
    return "\n".join(lines)


def build_structured_from_summary(*, body: str, transcript: str) -> dict[str, Any]:
    ticket_ids = merge_ticket_id_lists(
        extract_ticket_ids_from_text(body),
        extract_ticket_ids_from_text(transcript),
    )
    return {
        "ticket_ids": ticket_ids,
        "pending_actions": _extract_section_bullets(body, "Pending actions"),
        "open_questions": _extract_section_bullets(body, "Unresolved questions"),
    }


def _extract_section_bullets(body: str, heading: str) -> list[str]:
    marker = f"## {heading}"
    if marker not in body:
        return []
    section = body.split(marker, 1)[1]
    next_heading = section.find("\n## ")
    if next_heading != -1:
        section = section[:next_heading]
    items: list[str] = []
    for line in section.splitlines():
        stripped = line.strip()
        if stripped.startswith(("-", "*")):
            items.append(stripped.lstrip("-* ").strip())
    return items


async def summarize_messages(
    *,
    conversation: AssistantConversation,
    messages_to_summarize: list[AssistantMessage],
    through_sequence: int,
    previous_summary_body: str | None,
    llm_service: LLMService,
    memory_settings: MemorySettings,
) -> tuple[str, dict[str, Any]]:
    if not memory_settings.summary_enabled or not messages_to_summarize:
        return previous_summary_body or "", {}

    transcript = format_transcript(messages_to_summarize)
    user_prompt = build_summary_user_prompt(
        previous_summary=previous_summary_body,
        transcript=transcript,
    )
    request = LLMRequest(
        messages=[
            LLMMessage(role="system", content=MEMORY_SUMMARY_SYSTEM_PROMPT),
            LLMMessage(role="user", content=user_prompt),
        ],
        temperature=0.1,
        max_output_tokens=2048,
    )
    response = await llm_service.complete(request)
    body = response.content.strip()
    structured = build_structured_from_summary(body=body, transcript=transcript)
    logger.info(
        "conversation_summarized conversation_id=%s through_sequence=%s",
        conversation.id,
        through_sequence,
    )
    return body, structured