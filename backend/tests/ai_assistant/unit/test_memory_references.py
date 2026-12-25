"""Unit tests for ticket reference resolution."""

from __future__ import annotations

import unittest
from uuid import uuid4

from apps.ai_assistant.memory.references import (
    extract_ticket_ids_from_text,
    resolve_ticket_context,
)


class MemoryReferenceTests(unittest.TestCase):
    def test_extracts_uuid_from_text(self) -> None:
        ticket_id = str(uuid4())
        found = extract_ticket_ids_from_text(f"Please check ticket {ticket_id} for me.")
        self.assertEqual(found, [ticket_id.lower()])

    def test_vague_reference_uses_last_conversation_ticket(self) -> None:
        first = str(uuid4())
        second = str(uuid4())
        resolved = resolve_ticket_context(
            user_message="Can you add a comment to that ticket?",
            conversation_ticket_ids=[first, second],
        )
        self.assertEqual(resolved, [second])

    def test_explicit_uuid_overrides_vague_phrase(self) -> None:
        explicit = str(uuid4())
        resolved = resolve_ticket_context(
            user_message=f"I meant ticket {explicit}, not the other one.",
            conversation_ticket_ids=[str(uuid4())],
        )
        self.assertEqual(resolved, [explicit.lower()])