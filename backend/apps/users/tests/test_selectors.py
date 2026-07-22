from __future__ import annotations

from django.test import TestCase

from apps.core.enums import TicketPriority, TicketStatus
from apps.tickets.models import Ticket
from apps.users.models import User
from apps.users.selectors import get_user_by_id, list_users


class UserSelectorTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.active_user = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.inactive_user = User.objects.create_user(
            email="inactive@company.com",
            password="ChangeMe123!",
            first_name="Inactive",
            last_name="User",
            is_active=False,
        )

    def test_get_user_by_id_returns_user(self) -> None:
        user = get_user_by_id(user_id=self.active_user.id)

        self.assertIsNotNone(user)
        assert user is not None
        self.assertEqual(user.email, "alice@company.com")

    def test_get_user_by_id_returns_none_for_missing_user(self) -> None:
        import uuid

        self.assertIsNone(get_user_by_id(user_id=uuid.uuid4()))

    def test_get_user_by_id_can_exclude_inactive_users(self) -> None:
        self.assertIsNone(get_user_by_id(user_id=self.inactive_user.id, active_only=True))
        self.assertIsNotNone(get_user_by_id(user_id=self.inactive_user.id, active_only=False))

    def test_list_users_defaults_to_active_only(self) -> None:
        emails = set(list_users().values_list("email", flat=True))

        self.assertIn("alice@company.com", emails)
        self.assertNotIn("inactive@company.com", emails)

    def test_list_users_can_include_inactive(self) -> None:
        emails = set(list_users(active_only=False).values_list("email", flat=True))

        self.assertIn("inactive@company.com", emails)
