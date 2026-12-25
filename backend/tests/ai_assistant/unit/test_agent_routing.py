"""Unit tests for intent classification and routing plans."""

from __future__ import annotations

import unittest

from apps.ai_assistant.agents.intents import AssistantIntent, classify_intent
from apps.ai_assistant.agents.routing import plan_route


class AgentRoutingTests(unittest.TestCase):
    def test_sla_policy_uses_rag(self) -> None:
        intent = classify_intent(
            "What is the SLA policy for P1 tickets?",
            has_pending_operation=False,
            has_conversation_ticket_refs=False,
        )
        self.assertEqual(intent, AssistantIntent.KNOWLEDGE_BASE)
        plan = plan_route(intent)
        self.assertTrue(plan.use_rag)
        self.assertFalse(plan.use_mcp)

    def test_ticket_status_uses_mcp(self) -> None:
        intent = classify_intent(
            "What is the status of ticket 11111111-1111-1111-1111-111111111111?",
            has_pending_operation=False,
            has_conversation_ticket_refs=False,
        )
        self.assertEqual(intent, AssistantIntent.TICKET_INFO)
        plan = plan_route(intent)
        self.assertTrue(plan.use_mcp)
        self.assertEqual(plan.mcp_tool, "get_ticket_details")

    def test_follow_up_uses_memory_and_mcp(self) -> None:
        intent = classify_intent(
            "Any update on yesterday's refund issue?",
            has_pending_operation=False,
            has_conversation_ticket_refs=True,
        )
        self.assertEqual(intent, AssistantIntent.FOLLOW_UP)
        plan = plan_route(intent)
        self.assertTrue(plan.use_memory)
        self.assertTrue(plan.use_mcp)

    def test_change_status_to_in_progress(self) -> None:
        intent = classify_intent(
            "change status of ticket 28f7f29c-604b-41b9-8672-06e454d9e11e to in progress",
            has_pending_operation=False,
            has_conversation_ticket_refs=False,
        )
        self.assertEqual(intent, AssistantIntent.TICKET_STATUS_UPDATE)
        plan = plan_route(intent)
        self.assertEqual(plan.mcp_tool, "update_ticket_status")
        self.assertTrue(plan.requires_confirmation)

    def test_create_ticket_requires_confirmation(self) -> None:
        intent = classify_intent(
            "Create a ticket for my VPN login problem.",
            has_pending_operation=False,
            has_conversation_ticket_refs=False,
        )
        self.assertEqual(intent, AssistantIntent.TICKET_CREATE)
        plan = plan_route(intent)
        self.assertTrue(plan.requires_confirmation)
        self.assertTrue(plan.use_mcp)