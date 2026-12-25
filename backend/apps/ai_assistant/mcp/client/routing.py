"""Heuristics for when live ticket tools are needed vs static RAG."""

from __future__ import annotations

import re

_TICKET_UUID = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    re.I,
)

_MCP_KEYWORDS = (
    "ticket",
    "status",
    "comment",
    "assign",
    "create ticket",
    "open ticket",
    "my ticket",
    "search ticket",
)


def suggests_rag(user_message: str) -> bool:
    """Policy/FAQ/how-to — even when the word 'ticket' appears (e.g. SLA on tickets)."""
    if _TICKET_UUID.search(user_message):
        return False
    lowered = user_message.lower()
    if any(
        hint in lowered
        for hint in (
            "sla",
            "policy",
            "faq",
            "how do i",
            "what priority",
            "priority should",
            "lifecycle",
        )
    ):
        return True
    # "What is the SLA/policy/..." — not live ticket status lookups.
    if "what is the" in lowered and any(
        word in lowered for word in ("sla", "policy", "priority", "resolution", "lifecycle")
    ):
        return True
    return False


def suggests_ticket_tool(user_message: str) -> bool:
    """
    Return whether the message likely requires live ticket MCP tools.

    Policy/FAQ/how-to questions should use RAG instead.
    """
    if suggests_rag(user_message):
        return False
    lowered = user_message.lower()
    if _TICKET_UUID.search(user_message):
        return True
    return any(keyword in lowered for keyword in _MCP_KEYWORDS)