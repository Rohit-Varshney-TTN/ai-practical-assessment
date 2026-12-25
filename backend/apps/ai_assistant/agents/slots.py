"""Extract structured slots from natural-language turns (trusted parsing only)."""

from __future__ import annotations

import re

from apps.core.enums import TicketStatus

# Non-terminal workflow states (excludes closed/cancelled).
OPEN_TICKET_STATUS_VALUES = (
    TicketStatus.OPEN.value,
    TicketStatus.IN_PROGRESS.value,
    TicketStatus.RESOLVED.value,
)

_CREATE_PREFIX = re.compile(
    r"^\s*(?:please\s+)?(?:create|open|raise|log)\s+(?:a\s+)?(?:support\s+)?ticket(?:\s+for)?\s*(.*)$",
    re.I,
)

_VAGUE_CREATE_REMAINDER = re.compile(
    r"^(?:an?\s+)?(?:issue|problem|bug|request)\s+(?:with|about|for|on)\b",
    re.I,
)

_TICKET_UUID = re.compile(
    r"\b[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\b",
    re.I,
)


def extract_search_query(user_message: str) -> str:
    lowered = user_message.lower()
    for prefix in ("find my", "find the", "search for", "look up", "locate my"):
        if prefix in lowered:
            start = lowered.index(prefix) + len(prefix)
            return user_message[start:].strip(" .?!") or user_message.strip()
    return user_message.strip()


def resolve_ticket_search_scope(user_message: str) -> tuple[str, str]:
    """
    Map natural language to ticket list scope.

    Returns (scope, text_query) where scope is ``assigned``, ``created``, ``all``, or ``text``.
    """
    lowered = user_message.lower().strip()
    if any(
        phrase in lowered
        for phrase in (
            "assigned to me",
            "assigned to my account",
            "tickets assigned",
            "assign to me",
        )
    ):
        return "assigned", ""
    if re.search(r"\b(?:list|show)\s+(?:me\s+)?all\b", lowered) and "ticket" in lowered:
        return "all", ""
    if any(
        phrase in lowered
        for phrase in (
            "my tickets",
            "my ticket",
            "tickets i created",
            "created by me",
            "i created",
            "show my open",
            "list my",
            "my open tickets",
        )
    ):
        return "created", ""
    if re.search(r"\bmy\b", lowered) and "ticket" in lowered and "assigned" not in lowered:
        return "created", ""
    text = extract_search_query(user_message)
    return "text", text


def resolve_ticket_status_filter(user_message: str) -> tuple[str, ...] | None:
    """
    When the user asks for open/closed tickets, return status values to filter on.

    Returns None when no status filter applies (e.g. create-ticket phrasing).
    """
    lowered = user_message.lower().strip()
    if _CREATE_PREFIX.match(user_message):
        return None
    if re.search(r"\b(create|raise|log)\s+(?:a\s+)?(?:support\s+)?ticket\b", lowered):
        return None
    if re.search(r"\bopen\s+(?:a\s+)?(?:support\s+)?ticket\b", lowered):
        return None
    if "ticket" not in lowered:
        return None
    if "open" in lowered and "reopen" not in lowered:
        return OPEN_TICKET_STATUS_VALUES
    if re.search(r"\bclosed\b", lowered):
        return (TicketStatus.CLOSED.value,)
    if "cancelled" in lowered or "canceled" in lowered:
        return (TicketStatus.CANCELLED.value,)
    return None


def extract_comment_ticket_title_hint(user_message: str) -> str | None:
    uuid_match = _TICKET_UUID.search(user_message)
    if uuid_match:
        return uuid_match.group(0)
    quoted = re.search(r'\bon\s+ticket\s+"([^"]+)"', user_message, re.I)
    if quoted:
        return quoted.group(1).strip()
    quoted_single = re.search(r"\bon\s+ticket\s+'([^']+)'", user_message, re.I)
    if quoted_single:
        return quoted_single.group(1).strip()
    return None


_COMMENT_SLOT_FILL_MARKERS = (
    "what comment should i add",
    "what should i add to the ticket",
)


def assistant_asked_for_comment(assistant_message: str) -> bool:
    lowered = assistant_message.lower()
    return any(marker in lowered for marker in _COMMENT_SLOT_FILL_MARKERS)


def looks_like_comment_slot_fill(
    *,
    user_message: str,
    last_assistant_message: str | None,
) -> bool:
    """User is answering a prior assistant prompt for comment body text."""
    if not last_assistant_message or not assistant_asked_for_comment(last_assistant_message):
        return False
    text = user_message.strip()
    if len(text) < 2:
        return False
    lowered = text.lower()
    if re.search(r"\b(?:add|post|leave)\s+(?:a\s+)?comment\b", lowered):
        return False
    if _CREATE_PREFIX.match(text):
        return False
    if re.search(r"\bTitle:\s*", text, re.I) and re.search(r"\bDescription:\s*", text, re.I):
        return False
    return True


def extract_comment_text(user_message: str) -> str | None:
    on_ticket_uuid = re.search(
        r"\bcomment\s+on\s+ticket\s+[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\s*:\s*(.+)$",
        user_message,
        re.I | re.S,
    )
    if on_ticket_uuid:
        text = on_ticket_uuid.group(1).strip(" :.\"'")
        if text:
            return text

    on_previous_comment = re.search(
        r"\bcomment\s+on\s+previous\s+ticket\s+comment\s+(.+)$",
        user_message,
        re.I | re.S,
    )
    if on_previous_comment:
        text = on_previous_comment.group(1).strip(" :.\"'")
        if text:
            return text

    quoted_ticket = re.search(
        r'\bon\s+ticket\s+"[^"]+"\s*Comment:\s*(.+)$',
        user_message,
        re.I | re.S,
    )
    if quoted_ticket:
        text = quoted_ticket.group(1).strip(" :.\"'")
        if text:
            return text

    labeled = re.search(r"\bComment:\s*(.+)$", user_message, re.I | re.S)
    if labeled:
        text = labeled.group(1).strip(" :.\"'")
        if text:
            return text

    on_ticket = re.search(
        r"\b(?:add|leave|post)\s+(?:a\s+)?comment\s+on\s+(?:my\s+)?(?:previous\s+)?ticket\s*:\s*(.+)$",
        user_message,
        re.I | re.S,
    )
    if on_ticket:
        text = on_ticket.group(1).strip(" :.\"'")
        return text or None

    on_ticket_label = re.search(
        r"\b(?:add|leave|post)\s+(?:a\s+)?comment\s+on\s+ticket\b.*?\bComment:\s*(.+)$",
        user_message,
        re.I | re.S,
    )
    if on_ticket_label:
        text = on_ticket_label.group(1).strip(" :.\"'")
        return text or None

    on_previous_that = re.search(
        r"\b(?:add|leave|post)\s+(?:a\s+)?comment\s+on\s+previous\s+ticket\s+that\s+(.+)$",
        user_message,
        re.I | re.S,
    )
    if on_previous_that:
        text = on_previous_that.group(1).strip(" :.\"'")
        return text or None

    match = re.search(
        r"\b(?:add|leave|post)\s+(?:a\s+)?comment(?:\s+that|\s+saying|\s+to\s+say)?\s*(.*)$",
        user_message,
        re.I | re.S,
    )
    if match:
        text = match.group(1).strip(" :.\"'")
        if re.match(r"on\s+previous\s+ticket\s+that\s+", text, re.I):
            text = re.sub(r"^on\s+previous\s+ticket\s+that\s+", "", text, flags=re.I).strip()
        if text.lower().startswith("on ticket"):
            return None
        if text.lower().startswith("on previous ticket"):
            tail = re.sub(r"^on\s+previous\s+ticket\s+comment\s+", "", text, flags=re.I).strip()
            if tail and tail != text:
                return tail
            return None
        ticket_uuid_tail = re.search(
            r"^on\s+ticket\s+[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}\s*:\s*(.+)$",
            text,
            re.I | re.S,
        )
        if ticket_uuid_tail:
            return ticket_uuid_tail.group(1).strip(" :.\"'") or None
        return text or None
    return None


def resolve_comment_body(
    user_message: str,
    *,
    last_assistant_message: str | None = None,
) -> str | None:
    """Comment body from explicit phrasing or a slot-fill reply to the assistant."""
    body = extract_comment_text(user_message)
    if body:
        return body
    if looks_like_comment_slot_fill(
        user_message=user_message,
        last_assistant_message=last_assistant_message,
    ):
        return user_message.strip()
    return None


def _parse_structured_create_fields(user_message: str) -> dict[str, str] | None:
    normalized = re.sub(r"\s*[—–-]\s*", "\n", user_message)
    if not re.search(r"\bTitle:\s*", normalized, re.I):
        return None
    user_message = normalized
    title_m = re.search(r"\bTitle:\s*(.+?)(?=\s*Description:|\s*Priority:|\s*Assignee:|$)", user_message, re.I | re.S)
    desc_m = re.search(
        r"\bDescription:\s*(.+?)(?=\s*Priority:|\s*Assignee:|$)",
        user_message,
        re.I | re.S,
    )
    priority_m = re.search(r"\bPriority:\s*(\S+)", user_message, re.I)
    assignee_m = re.search(
        r"\bAssignee:\s*(.+?)(?=\s*(?:\n|Priority:|Description:)|$)",
        user_message,
        re.I | re.S,
    )
    if not title_m:
        return None
    return {
        "title": title_m.group(1).strip()[:200],
        "description": (desc_m.group(1).strip() if desc_m else ""),
        "priority": (priority_m.group(1).strip().lower() if priority_m else ""),
        "assignee": (assignee_m.group(1).strip() if assignee_m else ""),
    }


def _is_vague_create_remainder(remainder: str) -> bool:
    text = remainder.strip()
    if not text:
        return True
    if _VAGUE_CREATE_REMAINDER.match(text):
        return True
    if len(text) < 12:
        return True
    return False


def extract_ticket_create_draft(user_message: str) -> dict[str, str]:
    structured = _parse_structured_create_fields(user_message)
    if structured is not None:
        return {
            "title": structured.get("title", ""),
            "description": structured.get("description", ""),
            "priority": structured.get("priority", "") or "medium",
            "assignee": structured.get("assignee", ""),
        }

    match = _CREATE_PREFIX.match(user_message)
    if not match:
        return {"title": "", "description": "", "priority": "", "assignee": ""}

    remainder = match.group(1).strip()
    if _is_vague_create_remainder(remainder):
        return {"title": "", "description": "", "priority": "", "assignee": ""}

    title = ""
    description = ""
    if " - " in remainder:
        title, description = remainder.split(" - ", 1)
        title = title.strip()[:200]
        description = description.strip()
    else:
        title = remainder[:200] if remainder else ""
        description = remainder if len(remainder) > 20 else ""

    if title and not description:
        description = f"User reported: {title}"

    return {
        "title": title,
        "description": description,
        "priority": "medium" if title and description else "",
        "assignee": "",
    }