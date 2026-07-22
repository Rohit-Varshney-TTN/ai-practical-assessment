from __future__ import annotations

from django.test import SimpleTestCase

from apps.core.enums import TicketPriority, TicketStatus, UserRole
from apps.core.exceptions import ValidationAppError
from apps.core.utils.validation import (
    ensure_max_length,
    ensure_non_empty_string,
    normalize_whitespace,
    parse_uuid,
)


class EnumTests(SimpleTestCase):
    def test_ticket_priority_defaults_and_sort_order(self) -> None:
        self.assertEqual(TicketPriority.default(), TicketPriority.MEDIUM)
        self.assertEqual(TicketPriority.HIGH.sort_order, 3)

    def test_ticket_status_terminal_states(self) -> None:
        self.assertTrue(TicketStatus.CLOSED.is_terminal)
        self.assertFalse(TicketStatus.OPEN.is_terminal)

    def test_user_role_default(self) -> None:
        self.assertEqual(UserRole.default(), UserRole.USER)


class ValidationUtilityTests(SimpleTestCase):
    def test_normalize_whitespace(self) -> None:
        self.assertEqual(normalize_whitespace("  hello   world  "), "hello world")

    def test_ensure_non_empty_string_rejects_blank(self) -> None:
        with self.assertRaises(ValidationAppError):
            ensure_non_empty_string("   ", field_name="title")

    def test_ensure_max_length(self) -> None:
        with self.assertRaises(ValidationAppError):
            ensure_max_length("x" * 11, field_name="title", max_length=10)

    def test_parse_uuid(self) -> None:
        value = parse_uuid("550e8400-e29b-41d4-a716-446655440000")
        self.assertEqual(str(value), "550e8400-e29b-41d4-a716-446655440000")

        with self.assertRaises(ValidationAppError):
            parse_uuid("not-a-uuid")
