"""Prompts for conversation summarization."""

from __future__ import annotations

MEMORY_SUMMARY_SYSTEM_PROMPT = """\
You summarize support-assistant conversations for internal context only.

Produce a concise but complete summary. Use these markdown sections (all required):

## Original problem
## Troubleshooting and steps taken
## Ticket IDs
## Decisions made
## Pending actions
## Unresolved questions

Rules:
- Preserve ticket UUIDs exactly as they appeared.
- Do not invent ticket statuses or tool outcomes.
- Include pending confirmations or actions the user or assistant agreed to.
- Keep important constraints the user mentioned (product, deadline, access).
- Conversation history is not authoritative for current ticket state.
"""


def build_summary_user_prompt(
    *,
    previous_summary: str | None,
    transcript: str,
) -> str:
    parts = [
        "Summarize the conversation transcript below into the required sections.",
    ]
    if previous_summary and previous_summary.strip():
        parts.append(
            "Merge with the existing summary so no important detail is lost.",
        )
        parts.append("### Existing summary\n")
        parts.append(previous_summary.strip())
    parts.append("### Transcript to incorporate\n")
    parts.append(transcript.strip())
    return "\n\n".join(parts)