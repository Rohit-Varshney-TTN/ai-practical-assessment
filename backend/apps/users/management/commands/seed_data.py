"""Seed development and test data for the Support Ticket Management System."""

from __future__ import annotations

from django.core.management.base import BaseCommand
from django.db import transaction

from apps.users.seed import DEFAULT_SEED_PASSWORD, run_seed
from config.env import env


class Command(BaseCommand):
    help = "Load idempotent seed data for local development and testing."

    def add_arguments(self, parser) -> None:
        parser.add_argument(
            "--password",
            default=None,
            help=(
                "Password applied to newly created seed users. "
                f"Defaults to SEED_USER_PASSWORD env var or {DEFAULT_SEED_PASSWORD!r}."
            ),
        )

    @transaction.atomic
    def handle(self, *args, **options) -> None:
        password = options["password"] or env("SEED_USER_PASSWORD", DEFAULT_SEED_PASSWORD)

        def write(message: str) -> None:
            self.stdout.write(message)

        result = run_seed(password=password, stdout=write)

        self.stdout.write(
            self.style.SUCCESS(
                "Seed complete. "
                f"users(created={result.users_created}, updated={result.users_updated}, "
                f"total={result.total_users}) "
                f"tickets(created={result.tickets_created}, updated={result.tickets_updated}, "
                f"total={result.total_tickets}) "
                f"comments(created={result.comments_created}, total={result.total_comments})",
            ),
        )
