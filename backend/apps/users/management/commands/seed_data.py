"""Seed development and test data for the Support Ticket Management System."""

from __future__ import annotations

from typing import Any

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.users.models import User
from config.env import env

DEFAULT_SEED_PASSWORD = "ChangeMe123!"

SEED_USERS: list[dict[str, Any]] = [
    {
        "email": "alice@company.com",
        "first_name": "Alice",
        "last_name": "Johnson",
        "is_staff": False,
    },
    {
        "email": "bob@company.com",
        "first_name": "Bob",
        "last_name": "Smith",
        "is_staff": False,
    },
    {
        "email": "carol@company.com",
        "first_name": "Carol",
        "last_name": "Williams",
        "is_staff": False,
    },
    {
        "email": "dave@company.com",
        "first_name": "Dave",
        "last_name": "Brown",
        "is_staff": False,
    },
]


class Command(BaseCommand):
    help = "Load idempotent seed data for local development and testing."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--password",
            default=None,
            help=(
                "Password applied to seeded users when created or reset. "
                f"Defaults to SEED_USER_PASSWORD env var or {DEFAULT_SEED_PASSWORD!r}."
            ),
        )

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        password = options["password"] or env("SEED_USER_PASSWORD", DEFAULT_SEED_PASSWORD)
        created_count = 0
        updated_count = 0

        for user_data in SEED_USERS:
            email = user_data["email"]
            defaults = {
                "first_name": user_data["first_name"],
                "last_name": user_data["last_name"],
                "is_active": True,
                "is_staff": user_data.get("is_staff", False),
            }

            user, created = User.objects.get_or_create(email=email, defaults=defaults)

            if created:
                user.set_password(password)
                user.save(update_fields=["password"])
                created_count += 1
                self.stdout.write(self.style.SUCCESS(f"Created user {email}"))
                continue

            changed_fields: list[str] = []
            for field, value in defaults.items():
                if getattr(user, field) != value:
                    setattr(user, field, value)
                    changed_fields.append(field)

            if changed_fields:
                user.save(update_fields=changed_fields)
                updated_count += 1
                self.stdout.write(self.style.WARNING(f"Updated user {email}: {', '.join(changed_fields)}"))

        self.stdout.write(
            self.style.SUCCESS(
                f"Seed complete. created={created_count} updated={updated_count} total={len(SEED_USERS)}",
            ),
        )
