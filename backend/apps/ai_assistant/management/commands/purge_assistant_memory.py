"""Delete assistant conversations past the configured retention window."""

from __future__ import annotations

from django.core.management.base import BaseCommand

from apps.ai_assistant.memory.settings import get_memory_settings
from apps.ai_assistant.services.conversation_memory import get_conversation_memory_service


class Command(BaseCommand):
    help = "Purge assistant conversations older than ASSISTANT_MEMORY_RETENTION_DAYS."

    def add_arguments(self, parser) -> None:  # noqa: ANN001
        parser.add_argument(
            "--days",
            type=int,
            default=None,
            help="Override retention days (default: ASSISTANT_MEMORY_RETENTION_DAYS).",
        )

    def handle(self, *args, **options) -> None:  # noqa: ANN002, ANN003
        memory = get_memory_settings()
        days = options["days"] if options["days"] is not None else memory.retention_days
        if days is None or days <= 0:
            self.stdout.write(self.style.WARNING("Retention disabled; nothing purged."))
            return

        service = get_conversation_memory_service()
        deleted = service.purge_conversations_older_than(days=days)
        self.stdout.write(self.style.SUCCESS(f"Purged {deleted} conversation record(s)."))