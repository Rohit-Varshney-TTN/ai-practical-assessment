from __future__ import annotations

from django.core.management import call_command
from django.test import TestCase

from apps.comments.models import Comment
from apps.core.enums import TicketPriority, TicketStatus, UserRole
from apps.tickets.models import Ticket
from apps.users.models import User


class SeedDataCommandTests(TestCase):
    def test_seed_data_is_idempotent(self) -> None:
        call_command("seed_data", password="ChangeMe123!")
        self.assertEqual(User.objects.count(), 4)
        self.assertEqual(Ticket.objects.count(), 6)
        self.assertEqual(Comment.objects.count(), 4)

        call_command("seed_data", password="ChangeMe123!")
        self.assertEqual(User.objects.count(), 4)
        self.assertEqual(Ticket.objects.count(), 6)
        self.assertEqual(Comment.objects.count(), 4)

    def test_seed_data_covers_roles_statuses_and_priorities(self) -> None:
        call_command("seed_data", password="ChangeMe123!")

        bob = User.objects.get(email="bob@company.com")
        self.assertEqual(bob.role, UserRole.STAFF)
        self.assertTrue(bob.is_staff)

        statuses = set(Ticket.objects.values_list("status", flat=True))
        self.assertEqual(
            statuses,
            {
                TicketStatus.OPEN,
                TicketStatus.IN_PROGRESS,
                TicketStatus.RESOLVED,
                TicketStatus.CLOSED,
                TicketStatus.CANCELLED,
            },
        )

        priorities = set(Ticket.objects.values_list("priority", flat=True))
        self.assertEqual(
            priorities,
            {
                TicketPriority.LOW,
                TicketPriority.MEDIUM,
                TicketPriority.HIGH,
                TicketPriority.CRITICAL,
            },
        )

        laptop_ticket = Ticket.objects.get(title="Laptop running slowly")
        self.assertEqual(laptop_ticket.comments.count(), 3)
        self.assertEqual(Ticket.objects.get(title="VPN access not working").comments.count(), 0)

        alice = User.objects.get(email="alice@company.com")
        self.assertTrue(alice.check_password("ChangeMe123!"))
