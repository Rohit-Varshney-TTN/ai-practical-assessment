from __future__ import annotations

from django.test import TestCase

from apps.comments.models import Comment
from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.api.serializers import (
    TicketCreateSerializer,
    TicketDetailReadSerializer,
    TicketReadSerializer,
    TicketStatusTransitionSerializer,
    TicketUpdateSerializer,
)
from apps.tickets.exceptions import InvalidStatusTransitionError
from apps.tickets.models import Ticket
from apps.tickets.services import create_ticket
from apps.users.models import User


class TicketReadSerializerTests(TestCase):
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
        cls.ticket = create_ticket(
            title="VPN issue",
            description="Cannot connect.",
            created_by=cls.alice,
            assignee_id=cls.bob.id,
            priority=TicketPriority.HIGH,
        )

    def test_serializes_ticket_with_nested_users(self) -> None:
        data = TicketReadSerializer(self.ticket).data

        self.assertEqual(data["title"], "VPN issue")
        self.assertEqual(data["priority"], TicketPriority.HIGH)
        self.assertEqual(data["status"], TicketStatus.OPEN)
        self.assertEqual(data["assigned_user"]["email"], "bob@company.com")
        self.assertEqual(data["created_by"]["email"], "alice@company.com")
        self.assertRegex(data["created_at"], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")


class TicketDetailReadSerializerTests(TestCase):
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
        Comment.objects.create(
            ticket=cls.ticket,
            message="First comment.",
            created_by=cls.alice,
        )

    def test_includes_embedded_comments(self) -> None:
        ticket = Ticket.objects.prefetch_related("comments").get(pk=self.ticket.id)
        data = TicketDetailReadSerializer(ticket).data

        self.assertEqual(len(data["comments"]), 1)
        self.assertEqual(data["comments"][0]["message"], "First comment.")


class TicketCreateSerializerTests(TestCase):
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

    def test_creates_ticket_via_service(self) -> None:
        serializer = TicketCreateSerializer(
            data={
                "title": "New laptop request",
                "description": "Need a replacement device.",
                "priority": TicketPriority.HIGH,
                "assigned_user_id": str(self.bob.id),
            },
            context={"created_by": self.alice},
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        ticket = serializer.save()

        self.assertEqual(ticket.title, "New laptop request")
        self.assertEqual(ticket.priority, TicketPriority.HIGH)
        self.assertEqual(ticket.assigned_to, self.bob)
        self.assertEqual(ticket.created_by, self.alice)

    def test_rejects_blank_title(self) -> None:
        serializer = TicketCreateSerializer(
            data={"title": "  ", "description": "Valid description."},
            context={"created_by": self.alice},
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("title", serializer.errors)


class TicketUpdateSerializerTests(TestCase):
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
        cls.ticket = create_ticket(
            title="Original title",
            description="Original description.",
            created_by=cls.alice,
        )

    def test_updates_fields_via_service(self) -> None:
        serializer = TicketUpdateSerializer(
            instance=self.ticket,
            data={"title": "Updated title", "priority": TicketPriority.CRITICAL},
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        ticket = serializer.save()

        self.assertEqual(ticket.title, "Updated title")
        self.assertEqual(ticket.priority, TicketPriority.CRITICAL)

    def test_assigns_user_via_service(self) -> None:
        serializer = TicketUpdateSerializer(
            instance=self.ticket,
            data={"assigned_user_id": str(self.bob.id)},
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        ticket = serializer.save()

        self.assertEqual(ticket.assigned_to, self.bob)

    def test_rejects_status_field(self) -> None:
        serializer = TicketUpdateSerializer(
            instance=self.ticket,
            data={"status": TicketStatus.IN_PROGRESS},
            partial=True,
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("status", serializer.errors)

    def test_rejects_empty_update_payload(self) -> None:
        serializer = TicketUpdateSerializer(instance=self.ticket, data={}, partial=True)

        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)


class TicketStatusTransitionSerializerTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.ticket = create_ticket(
            title="Workflow ticket",
            description="Description.",
            created_by=cls.alice,
        )

    def test_transitions_status_via_service(self) -> None:
        serializer = TicketStatusTransitionSerializer(
            instance=self.ticket,
            data={"status": TicketStatus.IN_PROGRESS},
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        ticket = serializer.save()

        self.assertEqual(ticket.status, TicketStatus.IN_PROGRESS)

    def test_rejects_invalid_transition(self) -> None:
        serializer = TicketStatusTransitionSerializer(
            instance=self.ticket,
            data={"status": TicketStatus.RESOLVED},
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        with self.assertRaises(InvalidStatusTransitionError):
            serializer.save()
