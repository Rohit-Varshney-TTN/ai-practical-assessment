from __future__ import annotations

from django.test import TestCase

from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.models import Ticket
from apps.tickets.selectors import (
    filter_tickets_by_assignee,
    filter_tickets_by_creator,
    filter_tickets_by_priority,
    filter_tickets_by_status,
    get_ticket_by_id,
    list_tickets,
    search_tickets,
    search_tickets_by_description,
    search_tickets_by_title,
)
from apps.users.models import User


class TicketSelectorTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.bob = User.objects.create_user(
            email="bob@company.com",
            password="ChangeMe123!",
            first_name="Bob",
            last_name="Smith",
        )
        cls.open_ticket = Ticket.objects.create(
            title="VPN access not working",
            description="Cannot connect to VPN.",
            status=TicketStatus.OPEN,
            priority=TicketPriority.HIGH,
            created_by=cls.alice,
            assigned_to=cls.bob,
        )
        cls.closed_ticket = Ticket.objects.create(
            title="Monitor replacement complete",
            description="Display issue resolved.",
            status=TicketStatus.CLOSED,
            priority=TicketPriority.LOW,
            created_by=cls.alice,
            assigned_to=None,
        )

    def test_get_ticket_by_id_prefetches_related_users(self) -> None:
        ticket = get_ticket_by_id(ticket_id=self.open_ticket.id)

        self.assertIsNotNone(ticket)
        assert ticket is not None
        with self.assertNumQueries(0):
            self.assertEqual(ticket.created_by.email, "alice@company.com")
            self.assertEqual(ticket.assigned_to.email, "bob@company.com")

    def test_list_tickets_returns_queryset(self) -> None:
        self.assertEqual(list_tickets().count(), 2)

    def test_search_tickets_matches_title_case_insensitive(self) -> None:
        results = search_tickets(query="vpn")

        self.assertEqual(results.count(), 1)
        self.assertEqual(results.first().title, "VPN access not working")

    def test_search_tickets_matches_description_case_insensitive(self) -> None:
        results = search_tickets(query="display issue")

        self.assertEqual(results.count(), 1)
        self.assertEqual(results.first().title, "Monitor replacement complete")

    def test_search_tickets_by_title_only(self) -> None:
        results = search_tickets_by_title(query="vpn")

        self.assertEqual(results.count(), 1)

    def test_search_tickets_by_description_only(self) -> None:
        results = search_tickets_by_description(query="display issue")

        self.assertEqual(results.count(), 1)

    def test_search_tickets_returns_empty_queryset_for_blank_query(self) -> None:
        self.assertEqual(search_tickets(query="   ").count(), 0)

    def test_filter_tickets_by_creator(self) -> None:
        results = filter_tickets_by_creator(creator_id=self.alice.id)

        self.assertEqual(results.count(), 2)

    def test_filter_tickets_by_status(self) -> None:
        results = filter_tickets_by_status(status=TicketStatus.CLOSED)

        self.assertEqual(results.count(), 1)
        self.assertEqual(results.first().title, "Monitor replacement complete")

    def test_filter_tickets_by_priority(self) -> None:
        results = filter_tickets_by_priority(priority=TicketPriority.HIGH)

        self.assertEqual(results.count(), 1)

    def test_filter_tickets_by_assignee(self) -> None:
        assigned = filter_tickets_by_assignee(assignee_id=self.bob.id)
        unassigned = filter_tickets_by_assignee(assignee_id=None)

        self.assertEqual(assigned.count(), 1)
        self.assertEqual(unassigned.count(), 1)
