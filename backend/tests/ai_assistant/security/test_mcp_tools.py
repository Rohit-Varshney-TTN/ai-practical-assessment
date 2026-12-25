"""MCP tool authorization and workflow tests."""

from __future__ import annotations

import unittest
from uuid import uuid4

from django.test import TestCase

from apps.ai_assistant.mcp.auth.context import mcp_user_context
from apps.ai_assistant.mcp.toolkit import (
    add_ticket_comment,
    create_ticket_tool,
    get_ticket_details,
    search_tickets_tool,
    update_ticket_status,
)
from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.models import Ticket
from apps.tickets.services.ticket import change_ticket_status, create_ticket
from apps.users.models import User


class MCPToolSecurityTests(TestCase):
    def setUp(self) -> None:
        self.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        self.bob = User.objects.create_user(
            email="bob@company.com",
            password="ChangeMe123!",
            first_name="Bob",
            last_name="Smith",
        )
        self.inactive = User.objects.create_user(
            email="inactive@company.com",
            password="ChangeMe123!",
            first_name="Inactive",
            last_name="User",
            is_active=False,
        )
        self.ticket = create_ticket(
            title="VPN access broken",
            description="Cannot connect to corporate VPN.",
            priority=TicketPriority.HIGH,
            created_by=self.alice,
        )

    def test_get_ticket_details_success(self) -> None:
        with mcp_user_context(self.bob):
            result = get_ticket_details(str(self.ticket.id))
        self.assertTrue(result["success"])
        self.assertEqual(result["data"]["ticket"]["title"], "VPN access broken")

    def test_get_ticket_details_requires_trusted_auth(self) -> None:
        result = get_ticket_details(str(self.ticket.id))
        self.assertFalse(result["success"])
        self.assertEqual(result["error"]["code"], "MCPAuthorizationError")

    def test_get_ticket_details_not_found(self) -> None:
        with mcp_user_context(self.alice):
            result = get_ticket_details(str(uuid4()))
        self.assertFalse(result["success"])
        self.assertEqual(result["error"]["code"], "MCPNotFoundError")

    def test_inactive_user_denied(self) -> None:
        with mcp_user_context(self.inactive):
            result = get_ticket_details(str(self.ticket.id))
        self.assertFalse(result["success"])
        self.assertEqual(result["error"]["code"], "MCPAuthorizationError")

    def test_search_tickets_returns_results(self) -> None:
        with mcp_user_context(self.alice):
            result = search_tickets_tool("VPN")
        self.assertTrue(result["success"])
        self.assertGreaterEqual(result["data"]["count"], 1)

    def test_create_ticket_requires_confirmation(self) -> None:
        with mcp_user_context(self.alice):
            preview = create_ticket_tool(
                title="Printer offline",
                description="Cannot print to floor 2.",
                priority="high",
            )
        self.assertTrue(preview["success"])
        self.assertEqual(preview["data"]["status"], "confirmation_required")
        self.assertNotIn(
            "Printer offline",
            Ticket.objects.filter(title="Printer offline").values_list("title", flat=True),
        )

    def test_create_ticket_executes_after_confirmation(self) -> None:
        with mcp_user_context(self.alice):
            preview = create_ticket_tool(
                title="Docking station broken",
                description="USB ports not working.",
                priority="medium",
            )
            token = preview["data"]["confirmation_token"]
            completed = create_ticket_tool(
                title="Docking station broken",
                description="USB ports not working.",
                priority="medium",
                confirmation_token=token,
            )
        self.assertTrue(completed["success"])
        self.assertEqual(completed["data"]["status"], "completed")
        self.assertTrue(
            Ticket.objects.filter(title="Docking station broken", created_by=self.alice).exists(),
        )

    def test_create_ticket_duplicate_detection(self) -> None:
        with mcp_user_context(self.alice):
            preview = create_ticket_tool(
                title="VPN access broken",
                description="New details about VPN.",
                priority="high",
            )
        self.assertTrue(preview["success"])
        self.assertEqual(preview["data"]["status"], "duplicate_review")
        self.assertGreaterEqual(len(preview["data"]["possible_duplicates"]), 1)

    def test_add_ticket_comment_success(self) -> None:
        with mcp_user_context(self.bob):
            result = add_ticket_comment(str(self.ticket.id), "Investigating now.")
        self.assertTrue(result["success"])
        self.assertIn("Investigating now.", result["data"]["comment"]["message"])

    def test_update_ticket_status_requires_confirmation(self) -> None:
        with mcp_user_context(self.alice):
            preview = update_ticket_status(str(self.ticket.id), TicketStatus.IN_PROGRESS)
        self.assertTrue(preview["success"])
        self.assertEqual(preview["data"]["status"], "confirmation_required")

    def test_update_ticket_status_executes_after_confirmation(self) -> None:
        with mcp_user_context(self.alice):
            preview = update_ticket_status(str(self.ticket.id), TicketStatus.IN_PROGRESS)
            token = preview["data"]["confirmation_token"]
            completed = update_ticket_status(
                str(self.ticket.id),
                TicketStatus.IN_PROGRESS,
                confirmation_token=token,
            )
        self.assertTrue(completed["success"])
        self.ticket.refresh_from_db()
        self.assertEqual(self.ticket.status, TicketStatus.IN_PROGRESS)

    def test_invalid_status_transition_rejected(self) -> None:
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.CLOSED)
        self.ticket.refresh_from_db()
        with mcp_user_context(self.alice):
            preview = update_ticket_status(str(self.ticket.id), TicketStatus.IN_PROGRESS)
        self.assertFalse(preview["success"])
        self.assertEqual(preview["error"]["code"], "MCPAuthorizationError")

    def test_invalid_ticket_id_validation(self) -> None:
        with mcp_user_context(self.alice):
            result = get_ticket_details("not-a-uuid")
        self.assertFalse(result["success"])
        self.assertEqual(result["error"]["code"], "MCPValidationError")

    def test_confirmation_token_cannot_be_reused(self) -> None:
        with mcp_user_context(self.alice):
            preview = create_ticket_tool(
                title="Single-use token",
                description="Testing replay protection.",
                priority="low",
            )
            token = preview["data"]["confirmation_token"]
            first = create_ticket_tool(
                title="Single-use token",
                description="Testing replay protection.",
                priority="low",
                confirmation_token=token,
            )
            replay = create_ticket_tool(
                title="Single-use token",
                description="Testing replay protection.",
                priority="low",
                confirmation_token=token,
            )
        self.assertTrue(first["success"])
        self.assertFalse(replay["success"])
        self.assertEqual(replay["error"]["code"], "MCPConfirmationError")


if __name__ == "__main__":
    unittest.main()