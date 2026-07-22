from __future__ import annotations

from django.test import SimpleTestCase

from apps.core.enums import TicketStatus
from apps.tickets.exceptions import InvalidStatusTransitionError
from apps.tickets.services.workflow import (
    TicketStatusStateMachine,
    ticket_status_state_machine,
    validate_status_transition,
)

VALID_TRANSITIONS: tuple[tuple[TicketStatus, TicketStatus, str], ...] = (
    (TicketStatus.OPEN, TicketStatus.IN_PROGRESS, "S-16.1"),
    (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED, "S-16.2"),
    (TicketStatus.RESOLVED, TicketStatus.CLOSED, "S-16.3"),
    (TicketStatus.OPEN, TicketStatus.CANCELLED, "S-16.4"),
    (TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED, "S-16.5"),
)

INVALID_TRANSITIONS: tuple[tuple[TicketStatus, TicketStatus, str], ...] = (
    (TicketStatus.OPEN, TicketStatus.RESOLVED, "F-17.1"),
    (TicketStatus.OPEN, TicketStatus.CLOSED, "F-17.2"),
    (TicketStatus.RESOLVED, TicketStatus.OPEN, "F-17.3"),
    (TicketStatus.RESOLVED, TicketStatus.IN_PROGRESS, "F-17.4"),
    (TicketStatus.CLOSED, TicketStatus.OPEN, "F-17.5"),
    (TicketStatus.CLOSED, TicketStatus.IN_PROGRESS, "F-17.6"),
    (TicketStatus.CANCELLED, TicketStatus.OPEN, "F-17.7"),
    (TicketStatus.IN_PROGRESS, TicketStatus.OPEN, "F-17.8"),
    (TicketStatus.RESOLVED, TicketStatus.CANCELLED, "F-17.9"),
)


class TicketStatusStateMachineTests(SimpleTestCase):
    def setUp(self) -> None:
        self.state_machine = TicketStatusStateMachine()

    def test_valid_transitions_are_permitted(self) -> None:
        for from_status, to_status, scenario_id in VALID_TRANSITIONS:
            with self.subTest(scenario=scenario_id, from_status=from_status, to_status=to_status):
                self.assertTrue(
                    self.state_machine.can_transition(
                        from_status=from_status,
                        to_status=to_status,
                    )
                )
                self.state_machine.validate_transition(
                    from_status=from_status,
                    to_status=to_status,
                )

    def test_invalid_transitions_raise_domain_exception(self) -> None:
        for from_status, to_status, scenario_id in INVALID_TRANSITIONS:
            with self.subTest(scenario=scenario_id, from_status=from_status, to_status=to_status):
                self.assertFalse(
                    self.state_machine.can_transition(
                        from_status=from_status,
                        to_status=to_status,
                    )
                )
                with self.assertRaises(InvalidStatusTransitionError) as context:
                    self.state_machine.validate_transition(
                        from_status=from_status,
                        to_status=to_status,
                    )

                error = context.exception
                self.assertEqual(error.from_status, from_status.value)
                self.assertEqual(error.to_status, to_status.value)
                self.assertIn("Cannot transition from", error.message)

    def test_invalid_transition_includes_allowed_targets_in_details(self) -> None:
        with self.assertRaises(InvalidStatusTransitionError) as context:
            self.state_machine.validate_transition(
                from_status=TicketStatus.OPEN,
                to_status=TicketStatus.RESOLVED,
            )

        error = context.exception
        self.assertEqual(error.allowed_targets, ("cancelled", "in_progress"))
        self.assertEqual(
            error.details[0].message,
            "Allowed transitions from open: cancelled, in_progress.",
        )

    def test_terminal_states_expose_no_outgoing_transitions(self) -> None:
        for terminal_status in (TicketStatus.CLOSED, TicketStatus.CANCELLED):
            with self.subTest(status=terminal_status):
                self.assertEqual(
                    self.state_machine.get_allowed_targets(terminal_status),
                    frozenset(),
                )

    def test_same_status_transition_is_allowed_without_error(self) -> None:
        for status in TicketStatus:
            with self.subTest(status=status):
                self.assertTrue(
                    self.state_machine.can_transition(
                        from_status=status,
                        to_status=status,
                    )
                )
                self.state_machine.validate_transition(
                    from_status=status,
                    to_status=status,
                )

    def test_string_status_values_are_normalized(self) -> None:
        self.state_machine.validate_transition(
            from_status="open",
            to_status="in_progress",
        )

        with self.assertRaises(InvalidStatusTransitionError):
            self.state_machine.validate_transition(
                from_status="open",
                to_status="closed",
            )

    def test_invalid_status_value_raises_value_error(self) -> None:
        with self.assertRaises(ValueError):
            self.state_machine.validate_transition(
                from_status="not-a-status",
                to_status=TicketStatus.OPEN,
            )

    def test_shared_instance_matches_class_behavior(self) -> None:
        self.assertIsInstance(ticket_status_state_machine, TicketStatusStateMachine)
        validate_status_transition(
            from_status=TicketStatus.OPEN,
            to_status=TicketStatus.IN_PROGRESS,
        )

    def test_get_allowed_targets_for_non_terminal_states(self) -> None:
        self.assertEqual(
            self.state_machine.get_allowed_targets(TicketStatus.OPEN),
            frozenset({TicketStatus.IN_PROGRESS, TicketStatus.CANCELLED}),
        )
        self.assertEqual(
            self.state_machine.get_allowed_targets(TicketStatus.IN_PROGRESS),
            frozenset({TicketStatus.RESOLVED, TicketStatus.CANCELLED}),
        )
        self.assertEqual(
            self.state_machine.get_allowed_targets(TicketStatus.RESOLVED),
            frozenset({TicketStatus.CLOSED}),
        )

    def test_closed_to_cancelled_is_rejected(self) -> None:
        with self.assertRaises(InvalidStatusTransitionError) as context:
            self.state_machine.validate_transition(
                from_status=TicketStatus.CLOSED,
                to_status=TicketStatus.CANCELLED,
            )

        self.assertEqual(context.exception.allowed_targets, ())
