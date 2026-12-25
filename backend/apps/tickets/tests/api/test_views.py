from __future__ import annotations

import uuid

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from apps.comments.models import Comment
from apps.core.enums import TicketPriority, TicketStatus
from apps.core.exceptions import ErrorCode
from apps.tickets.models import Ticket
from apps.tickets.services import change_ticket_status, create_ticket
from apps.users.models import User


class TicketAPITests(APITestCase):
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

    def setUp(self) -> None:
        self.client.force_authenticate(user=self.alice)

    def test_list_tickets_returns_paginated_results(self) -> None:
        create_ticket(
            title="First ticket",
            description="First description.",
            created_by=self.alice,
        )
        create_ticket(
            title="Second ticket",
            description="Second description.",
            created_by=self.alice,
        )

        response = self.client.get(reverse("ticket-list"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 2)
        self.assertEqual(len(response.data["results"]), 2)
        self.assertIn("next", response.data)
        self.assertIn("previous", response.data)
        self.assertNotIn("comments", response.data["results"][0])

    def test_list_tickets_requires_authentication(self) -> None:
        self.client.force_authenticate(user=None)

        response = self.client.get(reverse("ticket-list"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data["error"]["code"], ErrorCode.AUTHENTICATION_REQUIRED)

    def test_list_tickets_supports_ordering(self) -> None:
        create_ticket(
            title="Alpha ticket",
            description="Alpha description.",
            created_by=self.alice,
            priority=TicketPriority.LOW,
        )
        create_ticket(
            title="Zulu ticket",
            description="Zulu description.",
            created_by=self.alice,
            priority=TicketPriority.HIGH,
        )

        response = self.client.get(reverse("ticket-list"), {"ordering": "title"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        titles = [item["title"] for item in response.data["results"]]
        self.assertEqual(titles, sorted(titles))

    def test_list_tickets_rejects_invalid_ordering(self) -> None:
        response = self.client.get(reverse("ticket-list"), {"ordering": "invalid"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_list_tickets_scope_mine_limits_to_creator(self) -> None:
        create_ticket(
            title="Alice ticket",
            description="Created by Alice.",
            created_by=self.alice,
        )
        create_ticket(
            title="Bob ticket",
            description="Created by Bob.",
            created_by=self.bob,
        )

        self.client.force_authenticate(user=self.alice)
        all_response = self.client.get(reverse("ticket-list"))
        self.assertEqual(all_response.status_code, status.HTTP_200_OK)
        self.assertGreaterEqual(all_response.data["count"], 2)

        mine_response = self.client.get(reverse("ticket-list"), {"scope": "mine"})
        self.assertEqual(mine_response.status_code, status.HTTP_200_OK)
        mine_titles = {item["title"] for item in mine_response.data["results"]}
        self.assertIn("Alice ticket", mine_titles)
        self.assertNotIn("Bob ticket", mine_titles)
        self.assertTrue(
            all(item["created_by"]["email"] == self.alice.email for item in mine_response.data["results"])
        )

    def test_list_tickets_rejects_invalid_scope(self) -> None:
        response = self.client.get(reverse("ticket-list"), {"scope": "team"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_list_tickets_filters_by_status(self) -> None:
        create_ticket(
            title="Open ticket",
            description="Open description.",
            created_by=self.alice,
        )
        closed = create_ticket(
            title="Closed ticket",
            description="Closed description.",
            created_by=self.alice,
        )
        change_ticket_status(ticket_id=closed.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=closed.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=closed.id, status=TicketStatus.CLOSED)

        response = self.client.get(reverse("ticket-list"), {"status": TicketStatus.OPEN})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["status"], TicketStatus.OPEN)

    def test_list_tickets_filters_by_priority_and_assignee(self) -> None:
        create_ticket(
            title="High priority assigned",
            description="Assigned to Bob.",
            created_by=self.alice,
            assignee_id=self.bob.id,
            priority=TicketPriority.HIGH,
        )
        create_ticket(
            title="Low priority unassigned",
            description="No assignee.",
            created_by=self.alice,
            priority=TicketPriority.LOW,
        )

        response = self.client.get(
            reverse("ticket-list"),
            {
                "priority": TicketPriority.HIGH,
                "assigned_user": str(self.bob.id),
            },
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "High priority assigned")

    def test_list_tickets_search_matches_title(self) -> None:
        create_ticket(
            title="Unique VPN outage",
            description="Generic description.",
            created_by=self.alice,
        )

        response = self.client.get(reverse("ticket-list"), {"title": "vpn"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_list_tickets_search_matches_description(self) -> None:
        create_ticket(
            title="Generic title",
            description="Printer jam on floor 3",
            created_by=self.alice,
        )

        response = self.client.get(reverse("ticket-list"), {"description": "printer jam"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_list_tickets_search_param_matches_title_or_description(self) -> None:
        create_ticket(
            title="Alpha",
            description="Contains keyword zebra",
            created_by=self.alice,
        )

        response = self.client.get(reverse("ticket-list"), {"search": "zebra"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)

    def test_list_tickets_combines_search_and_filters(self) -> None:
        create_ticket(
            title="VPN outage",
            description="Network issue",
            created_by=self.alice,
            priority=TicketPriority.HIGH,
        )
        create_ticket(
            title="VPN request",
            description="Access issue",
            created_by=self.alice,
            priority=TicketPriority.LOW,
        )

        response = self.client.get(
            reverse("ticket-list"),
            {"search": "vpn", "priority": TicketPriority.HIGH},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["count"], 1)
        self.assertEqual(response.data["results"][0]["title"], "VPN outage")

    def test_list_tickets_orders_by_updated_at(self) -> None:
        first = create_ticket(
            title="First ticket",
            description="First description.",
            created_by=self.alice,
        )
        second = create_ticket(
            title="Second ticket",
            description="Second description.",
            created_by=self.alice,
        )
        self.client.patch(
            reverse("ticket-detail", kwargs={"pk": first.id}),
            {"title": "First ticket updated"},
            format="json",
        )

        response = self.client.get(reverse("ticket-list"), {"ordering": "-updated_at"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["results"][0]["id"], str(first.id))

    def test_list_tickets_rejects_invalid_status_filter(self) -> None:
        response = self.client.get(reverse("ticket-list"), {"status": "not-a-status"})

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_list_tickets_rejects_unknown_assignee_filter(self) -> None:
        response = self.client.get(
            reverse("ticket-list"),
            {"assigned_user": str(uuid.uuid4())},
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_retrieve_ticket_includes_comments(self) -> None:
        ticket = create_ticket(
            title="Detail ticket",
            description="Detail description.",
            created_by=self.alice,
        )
        Comment.objects.create(
            ticket=ticket,
            message="Visible comment.",
            created_by=self.alice,
        )

        response = self.client.get(reverse("ticket-detail", kwargs={"pk": ticket.id}))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["id"], str(ticket.id))
        self.assertEqual(len(response.data["comments"]), 1)
        self.assertEqual(response.data["comments"][0]["message"], "Visible comment.")

    def test_retrieve_missing_ticket_returns_not_found(self) -> None:
        response = self.client.get(reverse("ticket-detail", kwargs={"pk": uuid.uuid4()}))

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["error"]["code"], ErrorCode.NOT_FOUND)

    def test_create_ticket_returns_ticket(self) -> None:
        response = self.client.post(
            reverse("ticket-list"),
            {
                "title": "New ticket",
                "description": "New description.",
                "priority": TicketPriority.HIGH,
                "assigned_user_id": str(self.bob.id),
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data["title"], "New ticket")
        self.assertEqual(response.data["priority"], TicketPriority.HIGH)
        self.assertEqual(response.data["status"], TicketStatus.OPEN)
        self.assertEqual(response.data["assigned_user"]["email"], "bob@company.com")
        self.assertEqual(response.data["created_by"]["email"], "alice@company.com")

    def test_create_ticket_rejects_invalid_payload(self) -> None:
        response = self.client.post(
            reverse("ticket-list"),
            {"title": "   ", "description": "Valid description."},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_update_ticket_returns_updated_ticket(self) -> None:
        ticket = create_ticket(
            title="Original title",
            description="Original description.",
            created_by=self.alice,
        )

        response = self.client.patch(
            reverse("ticket-detail", kwargs={"pk": ticket.id}),
            {"title": "Updated title", "assigned_user_id": str(self.bob.id)},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["title"], "Updated title")
        self.assertEqual(response.data["assigned_user"]["email"], "bob@company.com")

    def test_update_ticket_rejects_status_field(self) -> None:
        ticket = create_ticket(
            title="Workflow ticket",
            description="Description.",
            created_by=self.alice,
        )

        response = self.client.patch(
            reverse("ticket-detail", kwargs={"pk": ticket.id}),
            {"status": TicketStatus.IN_PROGRESS},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_delete_ticket_is_not_supported(self) -> None:
        ticket = create_ticket(
            title="Protected ticket",
            description="Description.",
            created_by=self.alice,
        )

        response = self.client.delete(reverse("ticket-detail", kwargs={"pk": ticket.id}))

        self.assertEqual(response.status_code, status.HTTP_405_METHOD_NOT_ALLOWED)
        self.assertEqual(response.data["error"]["code"], "METHOD_NOT_ALLOWED")
        self.assertTrue(Ticket.objects.filter(pk=ticket.id).exists())

    def test_list_tickets_orders_by_priority_severity(self) -> None:
        create_ticket(
            title="Low priority",
            description="Description.",
            created_by=self.alice,
            priority=TicketPriority.LOW,
        )
        create_ticket(
            title="Critical priority",
            description="Description.",
            created_by=self.alice,
            priority=TicketPriority.CRITICAL,
        )
        create_ticket(
            title="Medium priority",
            description="Description.",
            created_by=self.alice,
            priority=TicketPriority.MEDIUM,
        )

        response = self.client.get(reverse("ticket-list"), {"ordering": "priority"})

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        priorities = [item["priority"] for item in response.data["results"]]
        self.assertEqual(
            priorities,
            [TicketPriority.LOW, TicketPriority.MEDIUM, TicketPriority.CRITICAL],
        )

    def test_transition_ticket_updates_status(self) -> None:
        ticket = create_ticket(
            title="Workflow ticket",
            description="Description.",
            created_by=self.alice,
        )

        response = self.client.post(
            reverse("ticket-transition", kwargs={"pk": ticket.id}),
            {"status": TicketStatus.IN_PROGRESS},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["status"], TicketStatus.IN_PROGRESS)
        self.assertNotIn("comments", response.data)

    def test_transition_ticket_rejects_invalid_transition(self) -> None:
        ticket = create_ticket(
            title="Invalid transition ticket",
            description="Description.",
            created_by=self.alice,
        )

        response = self.client.post(
            reverse("ticket-transition", kwargs={"pk": ticket.id}),
            {"status": TicketStatus.RESOLVED},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_422_UNPROCESSABLE_ENTITY)
        self.assertEqual(
            response.data["error"]["code"], ErrorCode.INVALID_STATUS_TRANSITION
        )

    def test_transition_ticket_on_terminal_ticket_is_rejected(self) -> None:
        ticket = create_ticket(
            title="Terminal ticket",
            description="Description.",
            created_by=self.alice,
        )
        change_ticket_status(ticket_id=ticket.id, status=TicketStatus.CANCELLED)

        response = self.client.post(
            reverse("ticket-transition", kwargs={"pk": ticket.id}),
            {"status": TicketStatus.IN_PROGRESS},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_422_UNPROCESSABLE_ENTITY)

    def test_transition_ticket_rejects_invalid_status_value(self) -> None:
        ticket = create_ticket(
            title="Bad status ticket",
            description="Description.",
            created_by=self.alice,
        )

        response = self.client.post(
            reverse("ticket-transition", kwargs={"pk": ticket.id}),
            {"status": "not-a-status"},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_transition_missing_ticket_returns_not_found(self) -> None:
        response = self.client.post(
            reverse("ticket-transition", kwargs={"pk": uuid.uuid4()}),
            {"status": TicketStatus.IN_PROGRESS},
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_404_NOT_FOUND)
        self.assertEqual(response.data["error"]["code"], ErrorCode.NOT_FOUND)
