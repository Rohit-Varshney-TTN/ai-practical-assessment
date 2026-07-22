from __future__ import annotations

from django.core.exceptions import ValidationError
from django.test import TestCase

from apps.core.enums import UserRole
from apps.users.models import User


class UserModelTests(TestCase):
    def test_create_user_with_email(self) -> None:
        user = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )

        self.assertEqual(user.email, "alice@company.com")
        self.assertTrue(user.check_password("ChangeMe123!"))
        self.assertTrue(user.is_active)
        self.assertFalse(user.is_staff)
        self.assertEqual(user.role, UserRole.USER)

    def test_email_is_normalized_to_lowercase(self) -> None:
        user = User.objects.create_user(
            email="  Alice@Company.COM  ",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )

        self.assertEqual(user.email, "alice@company.com")

    def test_blank_email_raises_validation_error(self) -> None:
        user = User(email="   ", first_name="A", last_name="B")
        with self.assertRaises(ValidationError):
            user.full_clean()

    def test_staff_user_role(self) -> None:
        user = User.objects.create_user(
            email="staff@company.com",
            password="ChangeMe123!",
            first_name="Staff",
            last_name="User",
            is_staff=True,
        )

        self.assertEqual(user.role, UserRole.STAFF)

    def test_full_name_property(self) -> None:
        user = User(first_name="Alice", last_name="Johnson", email="alice@company.com")
        self.assertEqual(user.full_name, "Alice Johnson")
