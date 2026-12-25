"""MCP service failure handling tests."""

from __future__ import annotations

from unittest.mock import patch

from django.db import DatabaseError
from django.test import TestCase

from apps.ai_assistant.mcp.auth.context import mcp_user_context
from apps.ai_assistant.mcp.toolkit import create_ticket_tool
from apps.users.models import User


class MCPFailureHandlingTests(TestCase):
    def setUp(self) -> None:
        self.user = User.objects.create_user(
            email="fail@company.com",
            password="ChangeMe123!",
            first_name="Fail",
            last_name="Case",
        )

    @patch("apps.ai_assistant.mcp.toolkit.create_ticket", side_effect=DatabaseError("db down"))
    def test_database_failure_returns_safe_error(self, _mock_create) -> None:
        with mcp_user_context(self.user):
            preview = create_ticket_tool(
                title="Database failure",
                description="Trigger error path.",
                priority="low",
            )
            token = preview["data"]["confirmation_token"]
            result = create_ticket_tool(
                title="Database failure",
                description="Trigger error path.",
                priority="low",
                confirmation_token=token,
            )
        self.assertFalse(result["success"])
        self.assertEqual(result["error"]["code"], "SERVICE_UNAVAILABLE")
        self.assertNotIn("db down", result["error"]["message"])