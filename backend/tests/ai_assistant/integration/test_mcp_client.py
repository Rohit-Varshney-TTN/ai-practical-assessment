"""Integration tests for the MCP client, adapter, and transports."""

from __future__ import annotations

import json
import unittest
from typing import Any
from unittest.mock import AsyncMock, MagicMock, patch
from uuid import uuid4

from asgiref.sync import async_to_sync
from django.test import TestCase

from apps.ai_assistant.mcp.auth.context import mcp_user_context, reset_mcp_user_context
from apps.ai_assistant.mcp.client.adapter import MCPToolAdapter
from apps.ai_assistant.mcp.client.connection import MCPConnectionManager
from apps.ai_assistant.mcp.client.factory import build_mcp_transport, create_mcp_tool_adapter
from apps.ai_assistant.mcp.client.inprocess import InProcessMCPTransport
from apps.ai_assistant.mcp.client.parser import envelope_from_mcp_result, envelope_from_toolkit_dict
from apps.ai_assistant.mcp.client.registry import APPROVED_MCP_TOOLS
from apps.ai_assistant.mcp.client.routing import suggests_rag, suggests_ticket_tool
from apps.ai_assistant.mcp.client.schemas import ToolDefinition
from apps.ai_assistant.mcp.exceptions import (
    MCPClientTimeoutError,
    MCPClientUnavailableError,
    MCPClientValidationError,
)
from apps.core.enums import TicketPriority
from apps.tickets.services.ticket import create_ticket
from apps.users.models import User


class FakeMCPTransport:
    def __init__(self, *, fail_connect: bool = False, tools: list[ToolDefinition] | None = None) -> None:
        self.fail_connect = fail_connect
        self.tools = tools or []
        self.connected = False
        self.call_tool_mock = AsyncMock()

    async def connect(self) -> None:
        if self.fail_connect:
            raise MCPClientUnavailableError("connect failed")
        self.connected = True

    async def disconnect(self) -> None:
        self.connected = False

    async def list_tools(self) -> list[ToolDefinition]:
        return list(self.tools)

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        return await self.call_tool_mock(name, arguments)


class MCPRoutingTests(unittest.TestCase):
    def test_suggests_rag_for_sla_policy(self) -> None:
        self.assertTrue(suggests_rag("What is the SLA policy for P1 tickets?"))
        self.assertFalse(suggests_ticket_tool("What is the SLA policy for P1 tickets?"))

    def test_suggests_ticket_tool_for_status(self) -> None:
        self.assertTrue(suggests_ticket_tool("What is the current status of my ticket?"))
        self.assertTrue(suggests_ticket_tool(f"Status for ticket {uuid4()}"))


class MCPClientDiscoveryTests(unittest.IsolatedAsyncioTestCase):
    async def test_inprocess_discovers_approved_tools(self) -> None:
        transport = InProcessMCPTransport()
        adapter = await MCPToolAdapter.create(transport)
        try:
            names = {tool.name for tool in adapter.list_tools()}
            self.assertEqual(names, set(APPROVED_MCP_TOOLS))
            for tool in adapter.list_tools():
                self.assertTrue(tool.description)
                self.assertIn("properties", tool.input_schema)
        finally:
            await adapter.close()

    async def test_connection_manager_lifecycle(self) -> None:
        transport = InProcessMCPTransport()
        async with MCPConnectionManager(transport) as manager:
            self.assertEqual(len(manager.tools), len(APPROVED_MCP_TOOLS))
        transport2 = InProcessMCPTransport()
        manager = MCPConnectionManager(transport2)
        await manager.connect()
        await manager.disconnect()


class MCPClientInvocationTests(TestCase):
    def setUp(self) -> None:
        reset_mcp_user_context()
        self.user = User.objects.create_user(
            email="mcp-client@company.com",
            password="ChangeMe123!",
            first_name="MCP",
            last_name="Client",
        )
        self.ticket = create_ticket(
            title="Login issue",
            description="Cannot sign in to the portal.",
            priority=TicketPriority.MEDIUM,
            created_by=self.user,
        )

    async def _adapter(self) -> MCPToolAdapter:
        return await create_mcp_tool_adapter(transport=InProcessMCPTransport())

    @async_to_sync
    async def test_get_ticket_success(self) -> None:
        adapter = await self._adapter()
        try:
            with mcp_user_context(self.user):
                result = await adapter.invoke(
                    "get_ticket_details",
                    {"ticket_id": str(self.ticket.id)},
                )
            self.assertTrue(result.success)
            self.assertEqual(result.envelope.data["ticket"]["title"], "Login issue")
        finally:
            await adapter.close()

    @async_to_sync
    async def test_rejects_unapproved_tool(self) -> None:
        adapter = await self._adapter()
        try:
            with self.assertRaises(MCPClientValidationError):
                await adapter.invoke("delete_everything", {})
        finally:
            await adapter.close()

    @async_to_sync
    async def test_invalid_arguments(self) -> None:
        adapter = await self._adapter()
        try:
            with mcp_user_context(self.user):
                with self.assertRaises(MCPClientValidationError):
                    await adapter.invoke("search_tickets", {"query": "   "})
        finally:
            await adapter.close()

    @async_to_sync
    async def test_permission_denied_via_envelope(self) -> None:
        adapter = await self._adapter()
        try:
            result = await adapter.invoke(
                "get_ticket_details",
                {"ticket_id": str(self.ticket.id)},
            )
            self.assertFalse(result.success)
            self.assertIsNotNone(result.envelope.error)
            self.assertEqual(result.envelope.error.code, "MCPAuthorizationError")  # type: ignore[union-attr]
        finally:
            await adapter.close()

    @async_to_sync
    async def test_pending_context_on_create_preview(self) -> None:
        adapter = await self._adapter()
        try:
            with mcp_user_context(self.user):
                result = await adapter.invoke(
                    "create_ticket",
                    {
                        "title": "New login issue",
                        "description": "Still cannot log in.",
                        "priority": "medium",
                    },
                )
            self.assertTrue(result.success)
            self.assertIsNotNone(result.pending_user_context)
            assert result.pending_user_context is not None
            self.assertEqual(result.pending_user_context["status"], "confirmation_required")
            self.assertIn("confirmation_token", result.pending_user_context)
        finally:
            await adapter.close()


class MCPClientParserTests(unittest.TestCase):
    def test_envelope_from_toolkit_dict(self) -> None:
        payload = {"success": True, "data": {"count": 1}}
        envelope = envelope_from_toolkit_dict(payload)
        self.assertTrue(envelope.success)

    def test_malformed_mcp_json_raises(self) -> None:
        block = MagicMock()
        block.text = "not-json"
        result = MagicMock()
        result.isError = False
        result.content = [block]
        with self.assertRaises(MCPClientUnavailableError):
            envelope_from_mcp_result(result)

    def test_valid_mcp_json(self) -> None:
        block = MagicMock()
        block.text = json.dumps({"success": True, "data": {"ok": True}})
        result = MagicMock()
        result.isError = False
        result.content = [block]
        envelope = envelope_from_mcp_result(result)
        self.assertTrue(envelope.success)


class MCPClientFailureTests(unittest.IsolatedAsyncioTestCase):
    async def test_connect_failure(self) -> None:
        transport = FakeMCPTransport(fail_connect=True)
        with self.assertRaises(MCPClientUnavailableError):
            await MCPToolAdapter.create(transport)

    async def test_tool_not_discovered(self) -> None:
        transport = FakeMCPTransport(
            tools=[ToolDefinition(name="get_ticket_details", description="x", input_schema={})],
        )
        adapter = await MCPToolAdapter.create(transport)
        try:
            with self.assertRaises(MCPClientUnavailableError):
                await adapter.invoke("search_tickets", {"query": "vpn"})
        finally:
            await adapter.close()

    async def test_stdio_timeout_maps_to_client_timeout(self) -> None:
        from apps.ai_assistant.config import AssistantSettings, reset_assistant_settings_cache
        from apps.ai_assistant.mcp.client.stdio_transport import StdioMCPTransport

        reset_assistant_settings_cache()
        settings = AssistantSettings(mcp_request_timeout_seconds=1.0)
        transport = StdioMCPTransport(settings=settings)

        with patch(
            "apps.ai_assistant.mcp.client.stdio_transport.asyncio.wait_for",
            side_effect=TimeoutError,
        ):
            with self.assertRaises(MCPClientTimeoutError):
                await transport._run_with_timeout(AsyncMock())


class MCPFactoryTests(unittest.TestCase):
    def test_build_inprocess_by_default(self) -> None:
        from apps.ai_assistant.config import reset_assistant_settings_cache

        reset_assistant_settings_cache()
        transport = build_mcp_transport()
        self.assertIsInstance(transport, InProcessMCPTransport)