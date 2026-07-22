from __future__ import annotations

from django.test import TestCase

from apps.users.api.serializers import UserCreateSerializer, UserReadSerializer, UserUpdateSerializer
from apps.users.models import User


class UserReadSerializerTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.user = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )

    def test_serializes_user_summary_fields(self) -> None:
        data = UserReadSerializer(self.user).data

        self.assertEqual(
            data,
            {
                "id": str(self.user.id),
                "email": "alice@company.com",
                "first_name": "Alice",
                "last_name": "Johnson",
            },
        )


class UserCreateSerializerTests(TestCase):
    def test_creates_user_with_valid_input(self) -> None:
        serializer = UserCreateSerializer(
            data={
                "email": "new.user@company.com",
                "password": "ChangeMe123!",
                "first_name": "New",
                "last_name": "User",
            }
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        user = serializer.save()

        self.assertEqual(user.email, "new.user@company.com")
        self.assertTrue(user.check_password("ChangeMe123!"))

    def test_rejects_duplicate_email(self) -> None:
        User.objects.create_user(
            email="existing@company.com",
            password="ChangeMe123!",
            first_name="Existing",
            last_name="User",
        )
        serializer = UserCreateSerializer(
            data={
                "email": "existing@company.com",
                "password": "ChangeMe123!",
                "first_name": "Another",
                "last_name": "User",
            }
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("email", serializer.errors)

    def test_rejects_blank_first_name(self) -> None:
        serializer = UserCreateSerializer(
            data={
                "email": "blank@company.com",
                "password": "ChangeMe123!",
                "first_name": "   ",
                "last_name": "User",
            }
        )

        self.assertFalse(serializer.is_valid())
        self.assertIn("first_name", serializer.errors)


class UserUpdateSerializerTests(TestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.user = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )

    def test_updates_profile_fields(self) -> None:
        serializer = UserUpdateSerializer(
            instance=self.user,
            data={"first_name": "Alicia"},
            partial=True,
        )

        self.assertTrue(serializer.is_valid(), serializer.errors)
        updated = serializer.save()

        self.assertEqual(updated.first_name, "Alicia")
        self.assertEqual(updated.last_name, "Johnson")

    def test_rejects_empty_update_payload(self) -> None:
        serializer = UserUpdateSerializer(instance=self.user, data={}, partial=True)

        self.assertFalse(serializer.is_valid())
        self.assertIn("non_field_errors", serializer.errors)
