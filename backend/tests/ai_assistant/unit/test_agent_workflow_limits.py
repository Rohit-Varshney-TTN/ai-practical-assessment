"""Workflow reliability tests."""

from __future__ import annotations

import unittest
from unittest.mock import AsyncMock, MagicMock
from uuid import uuid4

from apps.ai_assistant.agents.config import MAX_MCP_TOOL_CALLS_PER_TURN
from apps.ai_assistant.agents.intents import AssistantIntent
from apps.ai_assistant.agents.routing import plan_route
from apps.ai_assistant.agents.state import AssistantWorkflowState, AuthenticatedUserContext
from apps.ai_assistant.agents.workflow import AssistantWorkflow, _result_from_invocation
from apps.ai_assistant.mcp.client.schemas import ToolInvocationResult
from apps.ai_assistant.mcp.schemas import ToolEnvelope, ToolErrorBody
from apps.ai_assistant.llm.service import LLMService
from apps.ai_assistant.llm.stub import StubLLMClient
from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.mcp.exceptions import MCPClientUnavailableError


class WorkflowLimitTests(unittest.IsolatedAsyncioTestCase):
    async def test_mcp_unavailable_sets_error_without_fabrication(self) -> None:
        settings = AssistantSettings(llm_provider="stub")
        llm = LLMService(settings=settings, client=StubLLMClient(settings=settings))
        workflow = AssistantWorkflow(rag=AsyncMock(), llm=llm)

        auth = AuthenticatedUserContext(
            user_id=uuid4(),
            email="user@company.com",
            is_active=True,
        )
        state = AssistantWorkflowState(
            user_message="status please",
            auth=auth,
            intent=AssistantIntent.TICKET_INFO,
            route_plan=plan_route(AssistantIntent.TICKET_INFO),
            resolved_ticket_ids=[str(uuid4())],
            phase="execute_mcp",
        )

        mcp = AsyncMock()
        mcp.invoke = AsyncMock(side_effect=MCPClientUnavailableError("down"))
        conversation = MagicMock()
        conversation.pending_operation = None

        user = MagicMock()
        user.is_active = True

        state = await workflow._run_mcp(state, user=user, mcp=mcp, conversation=conversation)
        self.assertTrue(state.error_state)
        self.assertEqual(state.phase, "respond")
        self.assertFalse(any(r.success for r in state.mcp_results))

    async def test_tool_call_budget_stops_loops(self) -> None:
        settings = AssistantSettings(llm_provider="stub")
        llm = LLMService(settings=settings, client=StubLLMClient(settings=settings))
        workflow = AssistantWorkflow(rag=AsyncMock(), llm=llm)
        state = AssistantWorkflowState(
            user_message="x",
            auth=AuthenticatedUserContext(user_id=uuid4(), email="a@b.com", is_active=True),
            intent=AssistantIntent.TICKET_INFO,
            route_plan=plan_route(AssistantIntent.TICKET_INFO),
            tool_calls_executed=MAX_MCP_TOOL_CALLS_PER_TURN,
            phase="execute_mcp",
        )
        mcp = AsyncMock()
        conversation = MagicMock()
        user = MagicMock()
        state = await workflow._run_mcp(state, user=user, mcp=mcp, conversation=conversation)
        mcp.invoke.assert_not_called()
        self.assertIn("limit", (state.error_state or "").lower())


class ResultFromInvocationTests(unittest.TestCase):
    def test_tool_envelope_error_uses_pydantic_fields(self) -> None:
        invoke_result = ToolInvocationResult(
            tool_name="get_ticket_details",
            envelope=ToolEnvelope(
                success=False,
                error=ToolErrorBody(code="not_found", message="Ticket was not found."),
            ),
            pending_user_context=None,
        )
        step = _result_from_invocation("get_ticket_details", invoke_result)
        self.assertFalse(step.success)
        self.assertEqual(step.error_code, "not_found")
        self.assertEqual(step.error_message, "Ticket was not found.")