from __future__ import annotations

import uuid

from django.test import TestCase

from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.exceptions import (
    InvalidStatusTransitionError,
    TicketNotEditableError,
    TicketNotFoundError,
)
from apps.tickets.models import Ticket
from apps.tickets.services import (
    assign_ticket,
    change_ticket_status,
    create_ticket,
    update_ticket,
    validate_status_transition,
)
from apps.users.exceptions import UserNotFoundError
from apps.users.models import User


class TicketServiceTests(TestCase):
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

    def test_create_ticket_sets_defaults_and_creator(self) -> None:
        ticket = create_ticket(
            title="VPN access not working",
            description="Cannot connect to VPN.",
            created_by=self.alice,
            assignee_id=self.bob.id,
        )

        self.assertEqual(ticket.status, TicketStatus.OPEN)
        self.assertEqual(ticket.priority, TicketPriority.MEDIUM)
        self.assertEqual(ticket.created_by, self.alice)
        self.assertEqual(ticket.assigned_to, self.bob)

    def test_update_ticket_updates_editable_fields(self) -> None:
        ticket = create_ticket(
            title="Original title",
            description="Original description.",
            created_by=self.alice,
        )

        updated = update_ticket(
            ticket_id=ticket.id,
            title="Updated title",
            priority=TicketPriority.HIGH,
        )

        self.assertEqual(updated.title, "Updated title")
        self.assertEqual(updated.priority, TicketPriority.HIGH)
        self.assertEqual(updated.description, "Original description.")

    def test_update_ticket_rejects_terminal_state(self) -> None:
        ticket = create_ticket(
            title="Closed ticket",
            description="Terminal ticket.",
            created_by=self.alice,
        )
        change_ticket_status(ticket_id=ticket.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=ticket.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=ticket.id, status=TicketStatus.CLOSED)

        with self.assertRaises(TicketNotEditableError):
            update_ticket(ticket_id=ticket.id, title="New title")

    def test_assign_ticket_and_unassign(self) -> None:
        ticket = create_ticket(
            title="Assignable ticket",
            description="Needs owner.",
            created_by=self.alice,
        )

        assigned = assign_ticket(ticket_id=ticket.id, assignee_id=self.bob.id)
        self.assertEqual(assigned.assigned_to, self.bob)

        unassigned = assign_ticket(ticket_id=ticket.id, assigned_to=None)
        self.assertIsNone(unassigned.assigned_to)

    def test_assign_ticket_rejects_inactive_user(self) -> None:
        inactive = User.objects.create_user(
            email="inactive@company.com",
            password="ChangeMe123!",
            first_name="Inactive",
            last_name="User",
            is_active=False,
        )
        ticket = create_ticket(
            title="Ticket",
            description="Description.",
            created_by=self.alice,
        )

        with self.assertRaises(UserNotFoundError):
            assign_ticket(ticket_id=ticket.id, assignee_id=inactive.id)

    def test_change_ticket_status_allows_valid_transition(self) -> None:
        ticket = create_ticket(
            title="Workflow ticket",
            description="Description.",
            created_by=self.alice,
        )

        updated = change_ticket_status(ticket_id=ticket.id, status=TicketStatus.IN_PROGRESS)

        self.assertEqual(updated.status, TicketStatus.IN_PROGRESS)

    def test_change_ticket_status_rejects_invalid_transition(self) -> None:
        ticket = create_ticket(
            title="Workflow ticket",
            description="Description.",
            created_by=self.alice,
        )

        with self.assertRaises(InvalidStatusTransitionError):
            change_ticket_status(ticket_id=ticket.id, status=TicketStatus.RESOLVED)

    def test_get_ticket_or_raise_for_missing_ticket(self) -> None:
        with self.assertRaises(TicketNotFoundError):
            update_ticket(ticket_id=uuid.uuid4(), title="Missing")


class WorkflowValidationTests(TestCase):
    def test_allowed_transitions(self) -> None:
        validate_status_transition(
            from_status=TicketStatus.OPEN,
            to_status=TicketStatus.IN_PROGRESS,
        )
        validate_status_transition(
            from_status=TicketStatus.RESOLVED,
            to_status=TicketStatus.CLOSED,
        )

    def test_same_status_is_allowed(self) -> None:
        validate_status_transition(
            from_status=TicketStatus.OPEN,
            to_status=TicketStatus.OPEN,
        )

    def test_disallowed_transition_raises(self) -> None:
        with self.assertRaises(InvalidStatusTransitionError):
            validate_status_transition(
                from_status=TicketStatus.OPEN,
                to_status=TicketStatus.RESOLVED,
            )

        with self.assertRaises(InvalidStatusTransitionError):
            validate_status_transition(
                from_status=TicketStatus.CLOSED,
                to_status=TicketStatus.OPEN,
            )
