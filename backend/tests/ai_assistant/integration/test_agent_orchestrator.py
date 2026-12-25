"""Integration tests for the support assistant orchestration workflow."""

from __future__ import annotations

from uuid import uuid4

from asgiref.sync import async_to_sync, sync_to_async
from django.test import TestCase

from apps.ai_assistant.agents.orchestrator import SupportAssistantOrchestrator
from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.llm.service import LLMService
from apps.ai_assistant.llm.stub import StubLLMClient
from apps.ai_assistant.mcp.auth.context import reset_mcp_user_context
from apps.ai_assistant.models import AssistantConversation
from apps.ai_assistant.rag.schemas import Citation, GroundedAnswer
from apps.core.enums import TicketPriority
from apps.tickets.services.ticket import create_ticket
from apps.users.models import User


class StubRagService:
    async def answer_knowledge_question(self, question: str) -> GroundedAnswer:
        return GroundedAnswer(
            answer="P1 incidents require a 15-minute response under the SLA policy.",
            citations=[Citation(source="02_priority_and_sla.md", section="SLA")],
            grounded=True,
            abstained=False,
        )


class AgentOrchestratorIntegrationTests(TestCase):
    def setUp(self) -> None:
        reset_mcp_user_context()
        self.user = User.objects.create_user(
            email="agent-user@company.com",
            password="ChangeMe123!",
            first_name="Agent",
            last_name="User",
        )
        self.settings = AssistantSettings(enabled=True, llm_provider="stub")
        llm = LLMService(settings=self.settings, client=StubLLMClient(settings=self.settings))
        self.orchestrator = SupportAssistantOrchestrator(
            settings=self.settings,
            rag=StubRagService(),  # type: ignore[arg-type]
            llm=llm,
        )
        self.ticket = create_ticket(
            title="Refund request",
            description="Customer waiting on refund processing.",
            priority=TicketPriority.MEDIUM,
            created_by=self.user,
        )

    @async_to_sync
    async def test_sla_question_routes_to_rag(self) -> None:
        result = await self.orchestrator.handle_message(
            user=self.user,
            message="What is the SLA policy?",
        )
        self.assertEqual(result.intent.value, "knowledge_base")
        self.assertTrue(any("rag=grounded" in item for item in result.execution_outcomes))
        self.assertTrue(result.citations)
        self.assertEqual(result.citations[0].source, "02_priority_and_sla.md")

    @async_to_sync
    async def test_ticket_status_routes_to_mcp(self) -> None:
        result = await self.orchestrator.handle_message(
            user=self.user,
            message=f"What is the current status of ticket {self.ticket.id}?",
        )
        self.assertEqual(result.intent.value, "ticket_info")
        self.assertTrue(any("mcp:get_ticket_details=success" in item for item in result.execution_outcomes))

    @async_to_sync
    async def test_follow_up_uses_memory_and_mcp(self) -> None:
        first = await self.orchestrator.handle_message(
            user=self.user,
            message=f"I contacted you about refund ticket {self.ticket.id}.",
        )
        second = await self.orchestrator.handle_message(
            user=self.user,
            message="Is there any update on yesterday's refund issue?",
            conversation_id=first.conversation_id,
        )
        self.assertEqual(second.conversation_id, first.conversation_id)
        self.assertEqual(second.intent.value, "follow_up")
        self.assertTrue(any("mcp:get_ticket_details=success" in item for item in second.execution_outcomes))

    @async_to_sync
    async def test_create_ticket_requires_confirmation_then_executes(self) -> None:
        preview = await self.orchestrator.handle_message(
            user=self.user,
            message=(
                "Create a ticket for VPN login failure - "
                "I cannot authenticate to VPN since this morning."
            ),
        )
        self.assertIn("confirm", preview.response.lower())
        self.assertEqual(preview.citations, [])
        conversation = await sync_to_async(AssistantConversation.objects.get)(
            pk=preview.conversation_id,
        )
        self.assertIsNotNone(conversation.pending_operation)

        confirmed = await self.orchestrator.handle_message(
            user=self.user,
            message="Yes, please confirm",
            conversation_id=preview.conversation_id,
        )
        self.assertTrue(
            any("confirmed:create_ticket=ok" in item for item in confirmed.execution_outcomes),
        )
        await sync_to_async(conversation.refresh_from_db)()
        self.assertIsNone(conversation.pending_operation)

    def test_conversation_memory_user_isolation(self) -> None:
        from apps.ai_assistant.exceptions import ConversationNotFoundError

        other = User.objects.create_user(
            email="other@company.com",
            password="ChangeMe123!",
            first_name="Other",
            last_name="User",
        )
        other_orch = SupportAssistantOrchestrator(
            settings=self.settings,
            rag=StubRagService(),  # type: ignore[arg-type]
            llm=self.orchestrator._llm,
        )

        async def run() -> None:
            first = await self.orchestrator.handle_message(
                user=self.user,
                message="Remember my VPN issue.",
            )
            with self.assertRaises(ConversationNotFoundError):
                await other_orch.handle_message(
                    user=other,
                    message="What did I say?",
                    conversation_id=first.conversation_id,
                )

        async_to_sync(run)()

    def test_classify_search_intent(self) -> None:
        from apps.ai_assistant.agents.intents import AssistantIntent, classify_intent

        intent = classify_intent(
            "Find my refund ticket",
            has_pending_operation=False,
            has_conversation_ticket_refs=False,
        )
        self.assertEqual(intent, AssistantIntent.TICKET_SEARCH)