from __future__ import annotations

from django.core.management import call_command
from django.test import TestCase

from apps.users.models import User


class SeedDataCommandTests(TestCase):
    def test_seed_data_is_idempotent(self) -> None:
        call_command("seed_data", password="ChangeMe123!")
        self.assertEqual(User.objects.count(), 4)

        call_command("seed_data", password="ChangeMe123!")
        self.assertEqual(User.objects.count(), 4)

        alice = User.objects.get(email="alice@company.com")
        self.assertEqual(alice.first_name, "Alice")
        self.assertTrue(alice.check_password("ChangeMe123!"))
