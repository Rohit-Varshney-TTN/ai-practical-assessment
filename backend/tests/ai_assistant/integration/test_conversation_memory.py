"""Integration tests for persistent conversation memory."""

from __future__ import annotations

from uuid import uuid4

from asgiref.sync import async_to_sync
from django.test import TestCase
from django.utils import timezone

from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.exceptions import ConversationNotFoundError
from apps.ai_assistant.llm.service import LLMService
from apps.ai_assistant.llm.stub import StubLLMClient
from apps.ai_assistant.memory.settings import MemorySettings
from apps.ai_assistant.models import (
    AssistantConversation,
    AssistantConversationSummary,
    AssistantMessage,
    MessageRole,
)
from apps.ai_assistant.services.conversation_memory import ConversationMemoryService
from apps.users.models import User


class ConversationMemoryIntegrationTests(TestCase):
    def setUp(self) -> None:
        self.alice = User.objects.create_user(
            email="alice-memory@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Mem",
        )
        self.bob = User.objects.create_user(
            email="bob-memory@company.com",
            password="ChangeMe123!",
            first_name="Bob",
            last_name="Mem",
        )
        settings = AssistantSettings(enabled=True, llm_provider="stub")
        client = StubLLMClient(settings=settings)
        self.memory_settings = MemorySettings(
            max_messages=10,
            summary_enabled=True,
            summary_threshold_messages=4,
            retention_days=30,
        )
        self.service = ConversationMemoryService(
            memory_settings=self.memory_settings,
            llm_service=LLMService(settings=settings, client=client),
        )

    def test_context_retained_across_service_instances(self) -> None:
        async def run() -> None:
            context = await self.service.prepare_user_turn(
                user=self.alice,
                user_message="I contacted you about my refund yesterday.",
            )
            conversation_id = context.conversation_id

            reloaded = ConversationMemoryService(
                memory_settings=self.memory_settings,
                llm_service=self.service._llm,
            )
            second = await reloaded.prepare_user_turn(
                user=self.alice,
                user_message="What happened to my previous issue?",
                conversation_id=conversation_id,
            )
            self.assertEqual(second.conversation_id, conversation_id)
            self.assertGreaterEqual(len(second.recent_messages), 2)
            self.assertIn("refund", second.recent_messages[0].content.lower())

        async_to_sync(run)()

    def test_user_isolation(self) -> None:
        conversation = self.service.create_conversation(user=self.alice)
        with self.assertRaises(ConversationNotFoundError):
            self.service.get_conversation_for_user_or_raise(
                user=self.bob,
                conversation_id=conversation.id,
            )

    def test_multiple_conversations_per_user(self) -> None:
        first = self.service.create_conversation(user=self.alice, title="Refund")
        second = self.service.create_conversation(user=self.alice, title="VPN")

        async def run() -> None:
            context_first = await self.service.prepare_user_turn(
                user=self.alice,
                user_message="Refund question",
                conversation_id=first.id,
            )
            context_second = await self.service.prepare_user_turn(
                user=self.alice,
                user_message="VPN question",
                conversation_id=second.id,
            )
            self.assertEqual(context_first.conversation_id, first.id)
            self.assertEqual(context_second.conversation_id, second.id)

        async_to_sync(run)()
        self.assertEqual(
            AssistantMessage.objects.filter(conversation=first).count(),
            1,
        )
        self.assertEqual(
            AssistantMessage.objects.filter(conversation=second).count(),
            1,
        )

    def test_ticket_reference_resolution_on_turn(self) -> None:
        ticket_id = str(uuid4())

        async def run():
            return await self.service.prepare_user_turn(
                user=self.alice,
                user_message=f"My login issue is tracked in ticket {ticket_id}.",
            )

        context = async_to_sync(run)()
        self.assertIn(ticket_id.lower(), context.resolved_ticket_ids)
        conversation = AssistantConversation.objects.get(pk=context.conversation_id)
        self.assertIn(ticket_id.lower(), conversation.referenced_ticket_ids)

    def test_vague_reference_after_explicit_ticket(self) -> None:
        ticket_id = str(uuid4())
        conversation = self.service.create_conversation(user=self.alice)

        async def run():
            await self.service.prepare_user_turn(
                user=self.alice,
                user_message=f"Ticket {ticket_id} needs a comment.",
                conversation_id=conversation.id,
            )
            return await self.service.prepare_user_turn(
                user=self.alice,
                user_message="Please add another comment to that ticket.",
                conversation_id=conversation.id,
            )

        follow_up = async_to_sync(run)()
        self.assertEqual(follow_up.resolved_ticket_ids, [ticket_id.lower()])

    def test_summarization_when_threshold_exceeded(self) -> None:
        conversation = self.service.create_conversation(user=self.alice)

        async def run() -> None:
            for index in range(5):
                await self.service.prepare_user_turn(
                    user=self.alice,
                    user_message=f"Message {index} about intermittent errors.",
                    conversation_id=conversation.id,
                )

        async_to_sync(run)()
        summary = AssistantConversationSummary.objects.filter(conversation=conversation).first()
        self.assertIsNotNone(summary)
        assert summary is not None
        self.assertGreater(summary.summarizes_through_sequence, 0)
        self.assertIn("assistant stub", summary.body.lower())

    def test_purge_old_conversations(self) -> None:
        conversation = self.service.create_conversation(user=self.alice)
        AssistantConversation.objects.filter(pk=conversation.id).update(
            updated_at=timezone.now() - timezone.timedelta(days=120),
        )
        deleted = self.service.purge_conversations_older_than(days=30)
        self.assertGreaterEqual(deleted, 1)
        self.assertFalse(AssistantConversation.objects.filter(pk=conversation.id).exists())

    def test_corrupted_summary_sequence_handled(self) -> None:
        conversation = self.service.create_conversation(user=self.alice)
        self.service.append_message(
            conversation=conversation,
            role=MessageRole.USER,
            content="Hello",
        )
        AssistantConversationSummary.objects.create(
            conversation=conversation,
            body="## Original problem\nTest",
            structured={"ticket_ids": []},
            summarizes_through_sequence=999,
        )
        context = self.service.build_agent_context(
            conversation=conversation,
            user_message="Follow up",
        )
        self.assertIsNotNone(context.summary)
        assert context.summary is not None
        self.assertLessEqual(context.summary.summarizes_through_sequence, 1)

    def test_delete_conversation_removes_messages(self) -> None:
        conversation = self.service.create_conversation(user=self.alice)
        self.service.append_message(
            conversation=conversation,
            role=MessageRole.USER,
            content="Hi",
        )
        self.service.delete_conversation(user=self.alice, conversation_id=conversation.id)
        self.assertEqual(AssistantMessage.objects.filter(conversation_id=conversation.id).count(), 0)

    def test_long_conversation_respects_max_messages_window(self) -> None:
        conversation = self.service.create_conversation(user=self.alice)

        async def run() -> None:
            for index in range(15):
                await self.service.prepare_user_turn(
                    user=self.alice,
                    user_message=f"Turn {index}",
                    conversation_id=conversation.id,
                )

        async_to_sync(run)()
        context = self.service.build_agent_context(
            conversation=conversation,
            user_message="Latest",
        )
        self.assertLessEqual(len(context.recent_messages), self.memory_settings.max_messages)