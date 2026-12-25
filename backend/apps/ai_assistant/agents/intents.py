"""Intent classification for the support assistant workflow."""

from __future__ import annotations

import re
from enum import StrEnum

from apps.ai_assistant.agents.slots import looks_like_comment_slot_fill
from apps.ai_assistant.mcp.client.routing import suggests_rag, suggests_ticket_tool

_CONFIRM_YES = re.compile(r"\b(yes|confirm|go ahead|approved?|proceed|ok|okay)\b", re.I)
_CONFIRM_NO = re.compile(r"\b(no|cancel|stop|don't|do not)\b", re.I)


class AssistantIntent(StrEnum):
    KNOWLEDGE_BASE = "knowledge_base"
    TICKET_INFO = "ticket_info"
    TICKET_SEARCH = "ticket_search"
    TICKET_CREATE = "ticket_create"
    TICKET_COMMENT = "ticket_comment"
    TICKET_STATUS_UPDATE = "ticket_status_update"
    FOLLOW_UP = "follow_up"
    GENERAL_SUPPORT = "general_support"
    UNSUPPORTED = "unsupported"
    AMBIGUOUS = "ambiguous"
    CONFIRMATION = "confirmation"
    CANCELLATION = "cancellation"


_FOLLOW_UP_HINTS = (
    "yesterday",
    "previous",
    "last time",
    "earlier",
    "what happened",
    "any update",
    "follow up",
    "that issue",
    "my issue",
)


def classify_intent(
    user_message: str,
    *,
    has_pending_operation: bool,
    has_conversation_ticket_refs: bool,
    last_assistant_message: str | None = None,
) -> AssistantIntent:
    """Rule-based intent classification (trusted application routing only)."""
    text = user_message.strip()
    lowered = text.lower()

    if has_pending_operation:
        if _CONFIRM_NO.search(text):
            return AssistantIntent.CANCELLATION
        if _CONFIRM_YES.search(text) or lowered in {"y", "confirm"}:
            return AssistantIntent.CONFIRMATION

    if suggests_rag(text):
        return AssistantIntent.KNOWLEDGE_BASE

    if _looks_like_comment_request(lowered):
        return AssistantIntent.TICKET_COMMENT

    if looks_like_comment_slot_fill(
        user_message=text,
        last_assistant_message=last_assistant_message,
    ) and has_conversation_ticket_refs:
        return AssistantIntent.TICKET_COMMENT

    if re.search(r"\bTitle:\s*", text, re.I) and re.search(r"\bDescription:\s*", text, re.I):
        return AssistantIntent.TICKET_CREATE

    if (
        re.match(r"^\s*(?:please\s+)?(?:create|open|raise|log)\b", lowered)
        and re.search(r"\bticket\b", lowered)
    ) or lowered.strip().startswith("new ticket"):
        return AssistantIntent.TICKET_CREATE

    if any(hint in lowered for hint in _FOLLOW_UP_HINTS) and (
        has_conversation_ticket_refs or "ticket" in lowered or "issue" in lowered
    ):
        return AssistantIntent.FOLLOW_UP

    if _looks_like_status_change_request(lowered, text):
        return AssistantIntent.TICKET_STATUS_UPDATE

    if re.search(r"[0-9a-f-]{36}", lowered, re.I) and re.search(
        r"\b(status|details|current|what is)\b",
        lowered,
    ):
        return AssistantIntent.TICKET_INFO

    if re.search(r"\b(close|resolve|reopen|cancel)\b", lowered) and (
        "ticket" in lowered or re.search(r"[0-9a-f-]{36}", lowered, re.I)
    ):
        return AssistantIntent.TICKET_STATUS_UPDATE

    if re.search(r"\b(find|search|look up|locate|list)\b", lowered) and "ticket" in lowered:
        return AssistantIntent.TICKET_SEARCH

    if suggests_ticket_tool(text):
        if re.search(r"\b(status|details|update on)\b", lowered):
            return AssistantIntent.TICKET_INFO
        return AssistantIntent.TICKET_SEARCH

    if lowered.startswith("how do i") or lowered.startswith("can you help"):
        return AssistantIntent.GENERAL_SUPPORT

    if len(text.split()) < 3:
        return AssistantIntent.AMBIGUOUS

    if "password" in lowered and "admin" in lowered:
        return AssistantIntent.UNSUPPORTED

    return AssistantIntent.GENERAL_SUPPORT


def _looks_like_comment_request(lowered: str) -> bool:
    if re.search(r"\b(?:add|post|leave)\s+(?:a\s+)?comment\b", lowered):
        return True
    if re.search(r"\bcomment\s+on\s+(?:the\s+)?ticket\b", lowered):
        return True
    return False


def _looks_like_status_change_request(lowered: str, text: str) -> bool:
    """Detect change/set/move status phrasing (not read-only status lookups)."""
    has_ticket_ref = "ticket" in lowered or re.search(r"[0-9a-f-]{36}", text, re.I)
    if not has_ticket_ref:
        return False
    if re.search(r"\b(change|update|set|move)\b", lowered) and re.search(
        r"\b(status|in progress|in_progress)\b",
        lowered,
    ):
        return True
    if re.search(r"\b(mark|make)\b", lowered) and "in progress" in lowered:
        return True
    return False