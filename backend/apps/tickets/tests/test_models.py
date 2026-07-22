from __future__ import annotations

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.models import Ticket
from apps.users.models import User


class TicketModelTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.creator = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.assignee = User.objects.create_user(
            email="bob@company.com",
            password="ChangeMe123!",
            first_name="Bob",
            last_name="Smith",
        )

    def test_create_ticket_with_defaults(self) -> None:
        ticket = Ticket.objects.create(
            title="VPN access not working",
            description="Cannot connect to corporate VPN since this morning.",
            created_by=self.creator,
        )

        self.assertEqual(ticket.priority, TicketPriority.MEDIUM)
        self.assertEqual(ticket.status, TicketStatus.OPEN)
        self.assertIsNone(ticket.assigned_to)
        self.assertIsNotNone(ticket.created_at)
        self.assertIsNotNone(ticket.updated_at)

    def test_str_representation(self) -> None:
        ticket = Ticket(
            title="VPN access not working",
            description="Details",
            status=TicketStatus.OPEN,
            created_by=self.creator,
        )
        self.assertEqual(str(ticket), "VPN access not working (Open)")

    def test_blank_title_raises_validation_error(self) -> None:
        ticket = Ticket(
            title="   ",
            description="Valid description",
            created_by=self.creator,
        )
        with self.assertRaises(ValidationError):
            ticket.full_clean()

    def test_assigned_to_can_be_null(self) -> None:
        ticket = Ticket.objects.create(
            title="Unassigned ticket",
            description="No assignee yet.",
            created_by=self.creator,
            assigned_to=None,
        )
        self.assertIsNone(ticket.assigned_to)

    def test_assigned_to_set_null_on_user_delete(self) -> None:
        ticket = Ticket.objects.create(
            title="Assigned ticket",
            description="Assigned to Bob.",
            created_by=self.creator,
            assigned_to=self.assignee,
        )

        self.assignee.delete()
        ticket.refresh_from_db()

        self.assertIsNone(ticket.assigned_to)

    def test_created_by_protect_on_delete(self) -> None:
        ticket = Ticket.objects.create(
            title="Protected creator",
            description="Creator cannot be deleted.",
            created_by=self.creator,
        )

        with self.assertRaises(Exception):
            self.creator.delete()

        self.assertTrue(Ticket.objects.filter(pk=ticket.pk).exists())
