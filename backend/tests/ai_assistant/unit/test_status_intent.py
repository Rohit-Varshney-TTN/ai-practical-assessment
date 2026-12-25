"""Status transition intent resolution for MCP tools."""

from __future__ import annotations

from django.test import SimpleTestCase

from apps.ai_assistant.mcp.exceptions import MCPAuthorizationError
from apps.ai_assistant.mcp.status_intent import resolve_effective_status_target
from apps.core.enums import TicketStatus


class StatusIntentTests(SimpleTestCase):
    def test_close_from_open_steps_to_in_progress(self) -> None:
        target = resolve_effective_status_target(
            current=TicketStatus.OPEN,
            requested=TicketStatus.CLOSED,
        )
        self.assertEqual(target, TicketStatus.IN_PROGRESS)

    def test_close_from_resolved_steps_to_closed(self) -> None:
        target = resolve_effective_status_target(
            current=TicketStatus.RESOLVED,
            requested=TicketStatus.CLOSED,
        )
        self.assertEqual(target, TicketStatus.CLOSED)

    def test_terminal_ticket_rejected(self) -> None:
        with self.assertRaises(MCPAuthorizationError):
            resolve_effective_status_target(
                current=TicketStatus.CLOSED,
                requested=TicketStatus.OPEN,
            )