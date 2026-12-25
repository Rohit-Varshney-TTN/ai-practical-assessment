"""JWT-based trusted MCP authentication."""

from __future__ import annotations

import os

from django.test import TestCase
from rest_framework_simplejwt.tokens import RefreshToken

from apps.ai_assistant.mcp.auth.context import reset_mcp_user_context
from apps.ai_assistant.mcp.toolkit import get_ticket_details
from apps.core.enums import TicketPriority
from apps.tickets.services.ticket import create_ticket
from apps.users.models import User


class MCPJWTAuthTests(TestCase):
    def setUp(self) -> None:
        reset_mcp_user_context()
        self.user = User.objects.create_user(
            email="jwt@company.com",
            password="ChangeMe123!",
            first_name="JWT",
            last_name="User",
        )
        self.ticket = create_ticket(
            title="Email sync issue",
            description="Mailbox not syncing.",
            priority=TicketPriority.LOW,
            created_by=self.user,
        )
        refresh = RefreshToken.for_user(self.user)
        self.token = str(refresh.access_token)

    def tearDown(self) -> None:
        reset_mcp_user_context()
        os.environ.pop("MCP_ACCESS_TOKEN", None)

    def test_trusted_jwt_env_allows_tool_access(self) -> None:
        os.environ["MCP_ACCESS_TOKEN"] = self.token
        result = get_ticket_details(str(self.ticket.id))
        self.assertTrue(result["success"])
        self.assertEqual(result["data"]["ticket"]["title"], "Email sync issue")

    def test_invalid_jwt_rejected(self) -> None:
        os.environ["MCP_ACCESS_TOKEN"] = "invalid-token"
        result = get_ticket_details(str(self.ticket.id))
        self.assertFalse(result["success"])
        self.assertEqual(result["error"]["code"], "MCPAuthorizationError")