from __future__ import annotations

from django.test import TestCase

from apps.comments.api.serializers import CommentCreateSerializer, CommentReadSerializer
from apps.comments.models import Comment
from apps.core.enums import TicketStatus
from apps.tickets.models import Ticket
from apps.tickets.services import change_ticket_status, create_ticket
from apps.users.models import User


class CommentReadSerializerTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.ticket = create_ticket(
            title="VPN issue",
            description="Cannot connect.",
            created_by=cls.alice,
        )
        cls.comment = Comment.objects.create(
            ticket=cls.ticket,
            message="Restarted the client.",
            created_by=cls.alice,
        )

    def test_serializes_comment_with_nested_author(self) -> None:
        data = CommentReadSerializer(self.comment).data

        self.assertEqual(data["id"], str(self.comment.id))
        self.assertEqual(data["ticket_id"], str(self.ticket.id))
        self.assertEqual(data["message"], "Restarted the client.")
        self.assertEqual(data["created_by"]["email"], "alice@company.com")
        self.assertRegex(data["created_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class CommentCreateSerializerTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.ticket = create_ticket(
            title="VPN issue",
            description="Cannot connect.",
            created_by=cls.alice,
        )

    def test_creates_comment_via_service(self) -> None:
        serializer = CommentCreateSerializer(
            data={"message": "Issue persists after restart."},
            context={"ticket_id": self.ticket.id, "created_by": self.alice},
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        comment = serializer.save()

        self.assertEqual(comment.ticket_id, self.ticket.id)
        self.assertEqual(comment.created_by, self.alice)
        self.assertEqual(comment.message, "Issue persists after restart.")

    def test_allows_comment_on_closed_ticket(self) -> None:
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.CLOSED)

        serializer = CommentCreateSerializer(
            data={"message": "Closing note."},
            context={"ticket_id": self.ticket.id, "created_by": self.alice},
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        comment = serializer.save()

        self.assertEqual(comment.message, "Closing note.")

    def test_rejects_blank_message(self) -> None:
        serializer = CommentCreateSerializer(
            data={"message": "   "},
            context={"ticket_id": self.ticket.id, "created_by": self.alice},
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("message", serializer.errors)
