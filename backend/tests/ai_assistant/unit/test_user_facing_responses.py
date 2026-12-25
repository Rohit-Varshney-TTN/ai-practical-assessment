"""User-facing reply formatting and sanitization."""

from __future__ import annotations

from django.test import SimpleTestCase

from apps.ai_assistant.agents.user_responses import format_search_tickets_response
from apps.ai_assistant.security.trust_boundary import sanitize_user_facing_reply, wrap_untrusted_data


class UserFacingResponseTests(SimpleTestCase):
    def test_sanitize_removes_untrusted_blocks(self) -> None:
        wrapped = wrap_untrusted_data(label="mcp_search_tickets", content='{"tickets": []}')
        raw = f"Here you go:\n{wrapped}\nAnd a summary."
        cleaned = sanitize_user_facing_reply(raw)
        self.assertNotIn("UNTRUSTED DATA", cleaned)
        self.assertNotIn("mcp_search_tickets", cleaned)
        self.assertIn("Here you go:", cleaned)
        self.assertIn("And a summary.", cleaned)

    def test_format_search_tickets_lists_humans(self) -> None:
        text = format_search_tickets_response(
            {
                "tickets": [
                    {
                        "id": "abc",
                        "title": "VPN issue",
                        "status": "open",
                        "priority": "medium",
                        "assigned_user_email": None,
                    },
                ],
            },
        )
        self.assertIn("VPN issue", text)
        self.assertIn("Open", text)
        self.assertNotIn("UNTRUSTED", text)