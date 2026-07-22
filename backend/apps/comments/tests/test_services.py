from __future__ import annotations

import uuid

from django.test import TestCase

from apps.comments.models import Comment
from apps.comments.services import add_comment
from apps.core.enums import TicketStatus
from apps.tickets.exceptions import TicketNotFoundError
from apps.tickets.models import Ticket
from apps.tickets.services import change_ticket_status, create_ticket
from apps.users.models import User


class CommentServiceTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.author = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.ticket = create_ticket(
            title="VPN access not working",
            description="Cannot connect to VPN.",
            created_by=cls.author,
        )

    def test_add_comment_persists_message(self) -> None:
        comment = add_comment(
            ticket_id=self.ticket.id,
            message="Restarted VPN client, still failing.",
            created_by=self.author,
        )

        self.assertEqual(comment.ticket, self.ticket)
        self.assertEqual(comment.created_by, self.author)
        self.assertEqual(Comment.objects.filter(ticket=self.ticket).count(), 1)

    def test_add_comment_allowed_on_closed_ticket(self) -> None:
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=self.ticket.id, status=TicketStatus.CLOSED)

        comment = add_comment(
            ticket_id=self.ticket.id,
            message="Post-closure follow-up.",
            created_by=self.author,
        )

        self.assertEqual(comment.message, "Post-closure follow-up.")

    def test_add_comment_raises_for_missing_ticket(self) -> None:
        with self.assertRaises(TicketNotFoundError):
            add_comment(
                ticket_id=uuid.uuid4(),
                message="Orphan comment.",
                created_by=self.author,
            )
