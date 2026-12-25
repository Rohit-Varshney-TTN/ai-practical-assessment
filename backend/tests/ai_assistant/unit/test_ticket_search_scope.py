"""Ticket search scope parsing for assistant MCP."""

from __future__ import annotations

from django.test import SimpleTestCase

from apps.ai_assistant.agents.slots import resolve_ticket_search_scope, resolve_ticket_status_filter
from apps.core.enums import TicketStatus


class TicketSearchScopeTests(SimpleTestCase):
    def test_assigned_to_me(self) -> None:
        scope, text = resolve_ticket_search_scope("list all tickets assigned to me")
        self.assertEqual(scope, "assigned")
        self.assertEqual(text, "")

    def test_my_tickets_created_scope(self) -> None:
        scope, text = resolve_ticket_search_scope("my tickets")
        self.assertEqual(scope, "created")
        self.assertEqual(text, "")

    def test_text_search(self) -> None:
        scope, text = resolve_ticket_search_scope("find VPN login tickets")
        self.assertEqual(scope, "text")
        self.assertIn("VPN", text)

    def test_open_tickets_status_filter(self) -> None:
        statuses = resolve_ticket_status_filter("Show my open tickets")
        self.assertIsNotNone(statuses)
        self.assertIn(TicketStatus.OPEN.value, statuses)
        self.assertNotIn(TicketStatus.CLOSED.value, statuses)

    def test_create_ticket_does_not_apply_open_filter(self) -> None:
        self.assertIsNone(resolve_ticket_status_filter("Create a ticket: VPN is down"))