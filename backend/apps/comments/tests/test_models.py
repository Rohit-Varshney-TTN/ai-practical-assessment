from __future__ import annotations

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.comments.models import Comment
from apps.tickets.models import Ticket
from apps.users.models import User


class CommentModelTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.author = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.ticket = Ticket.objects.create(
            title="VPN access not working",
            description="Cannot connect to corporate VPN since this morning.",
            created_by=cls.author,
        )

    def test_create_comment(self) -> None:
        comment = Comment.objects.create(
            ticket=self.ticket,
            message="I have restarted the VPN client but the issue persists.",
            created_by=self.author,
        )

        self.assertIsNotNone(comment.id)
        self.assertIsNotNone(comment.created_at)
        self.assertEqual(comment.ticket, self.ticket)

    def test_blank_message_raises_validation_error(self) -> None:
        comment = Comment(
            ticket=self.ticket,
            message="   ",
            created_by=self.author,
        )
        with self.assertRaises(ValidationError):
            comment.full_clean()

    def test_comment_deleted_when_ticket_deleted(self) -> None:
        comment = Comment.objects.create(
            ticket=self.ticket,
            message="Follow-up note.",
            created_by=self.author,
        )
        ticket_id = self.ticket.pk

        self.ticket.delete()

        self.assertFalse(Comment.objects.filter(pk=comment.pk).exists())
        self.assertFalse(Ticket.objects.filter(pk=ticket_id).exists())

    def test_created_by_protect_on_delete(self) -> None:
        Comment.objects.create(
            ticket=self.ticket,
            message="Protected author comment.",
            created_by=self.author,
        )

        with self.assertRaises(Exception):
            self.author.delete()

    def test_str_representation(self) -> None:
        comment = Comment(
            ticket=self.ticket,
            message="Short message",
            created_by=self.author,
        )
        self.assertIn("Comment on", str(comment))
        self.assertIn("Short message", str(comment))
