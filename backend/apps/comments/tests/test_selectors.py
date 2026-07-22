from __future__ import annotations

from django.test import TestCase

from apps.comments.models import Comment
from apps.comments.selectors import get_comments_for_ticket
from apps.tickets.models import Ticket
from apps.users.models import User


class CommentSelectorTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.author = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.other_author = User.objects.create_user(
            email="bob@company.com",
            password="ChangeMe123!",
            first_name="Bob",
            last_name="Smith",
        )
        cls.ticket = Ticket.objects.create(
            title="VPN access not working",
            description="Cannot connect to VPN.",
            created_by=cls.author,
        )
        cls.first_comment = Comment.objects.create(
            ticket=cls.ticket,
            message="First update.",
            created_by=cls.author,
        )
        cls.second_comment = Comment.objects.create(
            ticket=cls.ticket,
            message="Second update.",
            created_by=cls.other_author,
        )

    def test_get_comments_for_ticket_returns_chronological_queryset(self) -> None:
        comments = list(get_comments_for_ticket(ticket_id=self.ticket.id))

        self.assertEqual(len(comments), 2)
        self.assertEqual(comments[0].message, "First update.")
        self.assertEqual(comments[1].message, "Second update.")

    def test_get_comments_for_ticket_select_related_author(self) -> None:
        comments = list(get_comments_for_ticket(ticket_id=self.ticket.id))

        with self.assertNumQueries(0):
            self.assertEqual(comments[0].created_by.email, "alice@company.com")

    def test_get_comments_for_ticket_excludes_other_tickets(self) -> None:
        other_ticket = Ticket.objects.create(
            title="Other ticket",
            description="Different issue.",
            created_by=self.author,
        )
        Comment.objects.create(
            ticket=other_ticket,
            message="Unrelated comment.",
            created_by=self.author,
        )

        self.assertEqual(get_comments_for_ticket(ticket_id=self.ticket.id).count(), 2)
