"""Resolve ticket IDs from text and conversational follow-ups."""

from __future__ import annotations

import re
from uuid import UUID

_TICKET_UUID = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    re.I,
)

_VAGUE_TICKET_REFERENCE = re.compile(
    r"\b("
    r"that ticket|this ticket|the ticket|previous ticket|my ticket|"
    r"that issue|this issue|the issue|previous issue|my issue|"
    r"it\b|that one|the same ticket"
    r")\b",
    re.I,
)


def extract_ticket_ids_from_text(text: str) -> list[str]:
    """Return unique ticket UUID strings found in ``text``."""
    seen: set[str] = set()
    ordered: list[str] = []
    for match in _TICKET_UUID.findall(text):
        normalized = match.lower()
        if normalized not in seen:
            seen.add(normalized)
            ordered.append(normalized)
    return ordered


def merge_ticket_id_lists(*lists: list[str]) -> list[str]:
    seen: set[str] = set()
    merged: list[str] = []
    for ticket_ids in lists:
        for ticket_id in ticket_ids:
            normalized = ticket_id.lower()
            if normalized not in seen:
                seen.add(normalized)
                merged.append(normalized)
    return merged


def resolve_ticket_context(
    *,
    user_message: str,
    conversation_ticket_ids: list[str],
    last_message_ticket_ids: list[str] | None = None,
) -> list[str]:
    """
    Combine explicit UUIDs with conversational references.

    Vague phrases map to the most recently referenced ticket in the thread.
    """
    explicit = extract_ticket_ids_from_text(user_message)
    if explicit:
        return merge_ticket_id_lists(explicit)

    if _VAGUE_TICKET_REFERENCE.search(user_message):
        pass
    elif conversation_ticket_ids and re.search(
        r"\b(issue|ticket|refund)\b",
        user_message,
        re.I,
    ) and re.search(
        r"\b(yesterday|update|previous|earlier|follow up|refund)\b",
        user_message,
        re.I,
    ):
        pass
    else:
        return []

    if last_message_ticket_ids:
        return list(last_message_ticket_ids)

    if conversation_ticket_ids:
        return [conversation_ticket_ids[-1]]

    return []


def parse_uuid_list(values: list[str]) -> list[UUID]:
    parsed: list[UUID] = []
    for value in values:
        try:
            parsed.append(UUID(value))
        except ValueError:
            continue
    return parsed