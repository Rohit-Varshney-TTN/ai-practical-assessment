"""Comment vs create slot and intent parsing."""

from __future__ import annotations

from django.test import SimpleTestCase, TestCase

from apps.ai_assistant.agents.intents import AssistantIntent, classify_intent
from apps.ai_assistant.agents.slots import (
    extract_comment_text,
    extract_ticket_create_draft,
    looks_like_comment_slot_fill,
    resolve_comment_body,
    resolve_ticket_search_scope,
)


class CommentCreateIntentTests(SimpleTestCase):
    def test_add_comment_with_embedded_create_phrase_is_comment_not_create(self) -> None:
        message = (
            'Add comment on ticket "Create a ticket for an issue with login." '
            "Comment: Resolve this issue by EOD"
        )
        intent = classify_intent(message, has_pending_operation=False, has_conversation_ticket_refs=False)
        self.assertEqual(intent, AssistantIntent.TICKET_COMMENT)

    def test_bare_create_at_start_is_create(self) -> None:
        intent = classify_intent(
            "Create a ticket for an issue with login.",
            has_pending_operation=False,
            has_conversation_ticket_refs=False,
        )
        self.assertEqual(intent, AssistantIntent.TICKET_CREATE)

    def test_list_all_open_tickets_scope(self) -> None:
        scope, text = resolve_ticket_search_scope("list all the open tickets")
        self.assertEqual(scope, "all")
        self.assertEqual(text, "")


class CommentCreateSlotTests(SimpleTestCase):
    def test_comment_body_after_comment_label(self) -> None:
        body = extract_comment_text(
            'Add comment on ticket "VPN login" Comment: Resolve by EOD',
        )
        self.assertEqual(body, "Resolve by EOD")

    def test_comment_on_previous_ticket_that_phrase(self) -> None:
        body = extract_comment_text(
            "add comment on previous ticket that resolve this issue on priority",
        )
        self.assertEqual(body, "resolve this issue on priority")

    def test_comment_on_ticket_uuid_colon(self) -> None:
        tid = "e4087726-ebd5-463b-bcd5-d64e28860794"
        body = extract_comment_text(
            f"Add a comment on ticket {tid}: resolve this issue on priority",
        )
        self.assertEqual(body, "resolve this issue on priority")

    def test_previous_ticket_doubled_comment_word(self) -> None:
        body = extract_comment_text(
            "add comment on previous ticket comment resolve this issue on priority",
        )
        self.assertEqual(body, "resolve this issue on priority")

    def test_slot_fill_after_clarification(self) -> None:
        self.assertTrue(
            looks_like_comment_slot_fill(
                user_message="resolve this issue on priority",
                last_assistant_message="What comment should I add to the ticket?",
            ),
        )
        body = resolve_comment_body(
            "resolve this issue on priority",
            last_assistant_message="What comment should I add to the ticket?",
        )
        self.assertEqual(body, "resolve this issue on priority")

    def test_vague_create_prompts_for_fields(self) -> None:
        draft = extract_ticket_create_draft("Create a ticket for an issue with login.")
        self.assertEqual(draft["title"], "")
        self.assertEqual(draft["description"], "")
        self.assertEqual(draft["priority"], "")

    def test_structured_create_parses_fields(self) -> None:
        draft = extract_ticket_create_draft(
            "Title: VPN login fails\nDescription: MFA error since 8am.\nPriority: high",
        )
        self.assertEqual(draft["title"], "VPN login fails")
        self.assertIn("MFA", draft["description"])
        self.assertEqual(draft["priority"], "high")