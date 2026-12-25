"""Deterministic user-facing replies (no raw tool payloads)."""

from __future__ import annotations

from typing import Any


def format_search_tickets_response(data: dict[str, Any]) -> str:
    tickets = data.get("tickets") or []
    scope = str(data.get("list_scope") or "matching")
    if not tickets:
        if scope in ("assigned_to_you_open", "assigned_to_you"):
            if scope.endswith("_open"):
                return "You have no open tickets assigned to you right now."
            return "You have no tickets assigned to you right now."
        if scope in ("created_by_you_open", "created_by_you"):
            if scope.endswith("_open"):
                return "You have no open tickets that you created right now."
            return "You have not created any tickets yet."
        if scope == "open":
            return "I did not find any open tickets matching that search."
        return "I did not find any tickets matching that search."

    if scope == "assigned_to_you_open":
        header = "Here are your open tickets assigned to you:"
    elif scope == "assigned_to_you":
        header = "Here are tickets assigned to you:"
    elif scope == "created_by_you_open":
        header = "Here are your open tickets:"
    elif scope == "created_by_you":
        header = "Here are tickets you created:"
    elif scope in ("open", "all"):
        header = "Here are the open tickets:" if scope == "open" else "Here are all open tickets:"
    else:
        header = "Here are the matching tickets:"
    lines = [header, ""]
    for index, ticket in enumerate(tickets, start=1):
        if not isinstance(ticket, dict):
            continue
        title = ticket.get("title") or "Untitled"
        status = _humanize_token(ticket.get("status"))
        priority = _humanize_token(ticket.get("priority"))
        ticket_id = ticket.get("id") or ""
        assignee = ticket.get("assigned_user_email") or "Unassigned"
        lines.append(f"{index}. **{title}**")
        lines.append(f"   Status: {status} · Priority: {priority} · Assignee: {assignee}")
        if ticket_id:
            lines.append(f"   ID: `{ticket_id}`")
        lines.append("")
    lines.append("Ask for a ticket ID if you want full details.")
    return "\n".join(lines).strip()


def format_add_ticket_comment_response(
    data: dict[str, Any],
    *,
    ticket_id: str,
) -> str:
    comment = data.get("comment")
    if not isinstance(comment, dict):
        return "The comment could not be saved. Please try again from the ticket page."
    message = str(comment.get("message") or "").strip()
    comment_id = comment.get("id")
    if not message or not comment_id:
        return "The comment could not be saved. Please try again from the ticket page."
    parts = [
        "Your comment was saved on the ticket.",
        f"Ticket ID: `{ticket_id}`",
        f"Comment: {message}",
    ]
    return "\n".join(parts)


def format_ticket_detail_response(data: dict[str, Any]) -> str:
    ticket = data.get("ticket")
    if not isinstance(ticket, dict):
        return "I could not load that ticket."

    title = ticket.get("title") or "Untitled"
    status = _humanize_token(ticket.get("status"))
    priority = _humanize_token(ticket.get("priority"))
    ticket_id = ticket.get("id") or ""
    assignee = ticket.get("assigned_user_email") or "Unassigned"
    created_by = ticket.get("created_by_email") or "Unknown"

    parts = [
        f"**{title}**",
        f"Status: {status} · Priority: {priority}",
        f"Assignee: {assignee} · Created by: {created_by}",
    ]
    if ticket_id:
        parts.append(f"Ticket ID: `{ticket_id}`")
    description = (ticket.get("description") or "").strip()
    if description:
        snippet = description[:800] + ("…" if len(description) > 800 else "")
        parts.extend(["", "**Issue reported on the ticket (not an assistant error):**", snippet])
    return "\n".join(parts)


def try_deterministic_user_response(state) -> str | None:  # noqa: ANN001
    """Format MCP/RAG results directly when an LLM would only parrot tool JSON."""
    from apps.ai_assistant.agents.intents import AssistantIntent

    if state.final_response:
        return None

    if state.intent == AssistantIntent.KNOWLEDGE_BASE and state.rag_result and not state.rag_result.abstained:
        return state.rag_result.answer

    for step in reversed(state.mcp_results):
        if not step.success and step.error_message:
            return step.error_message

    for step in reversed(state.mcp_results):
        if not step.success or not step.data:
            continue
        if step.tool_name == "search_tickets":
            return format_search_tickets_response(step.data)
        if step.tool_name == "get_ticket_details":
            return format_ticket_detail_response(step.data)
        if step.tool_name == "add_ticket_comment":
            ticket_id = (state.resolved_ticket_ids or [""])[0]
            return format_add_ticket_comment_response(step.data, ticket_id=ticket_id)
        if step.tool_name == "create_ticket":
            formatted = format_create_ticket_completed_response(step.data)
            if formatted:
                return formatted

    return None


def format_create_ticket_completed_response(data: dict[str, Any]) -> str | None:
    ticket = data.get("ticket")
    if not isinstance(ticket, dict):
        return None
    ticket_id = ticket.get("id")
    title = ticket.get("title") or "Untitled"
    status = _humanize_token(ticket.get("status"))
    priority = _humanize_token(ticket.get("priority"))
    lines = [
        f"I created ticket **{title}**.",
        f"Ticket ID: `{ticket_id}`",
        f"Status: {status} · Priority: {priority}",
    ]
    description = (ticket.get("description") or "").strip()
    if description:
        lines.append(f"Description: {description[:500]}{'…' if len(description) > 500 else ''}")
    return "\n".join(lines)


def _humanize_token(value: object | None) -> str:
    if value is None:
        return "Unknown"
    text = str(value).replace("_", " ").strip()
    return text.title() if text else "Unknown"