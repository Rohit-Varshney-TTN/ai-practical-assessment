"""Ticket CSV export generation."""

from __future__ import annotations

import csv
from collections.abc import Iterator
from datetime import UTC, datetime

from django.db.models import QuerySet
from django.utils import timezone as django_tz

from apps.core.utils.datetime import to_api_datetime
from apps.tickets.models import Ticket

CSV_HEADERS: tuple[str, ...] = (
    "id",
    "title",
    "description",
    "priority",
    "status",
    "assigned_user_email",
    "created_by_email",
    "created_at",
    "updated_at",
)


class _CSVStream:
    """Write CSV rows directly into an iterator-friendly stream."""

    def write(self, value: str) -> str:
        return value


def export_filename(*, exported_at: datetime | None = None) -> str:
    """Build the download filename for a ticket export."""
    moment = exported_at or django_tz.now()
    if django_tz.is_naive(moment):
        moment = django_tz.make_aware(moment, UTC)
    date_label = django_tz.localtime(moment, UTC).strftime("%Y-%m-%d")
    return f"my-tickets-{date_label}.csv"


def ticket_to_csv_row(ticket: Ticket) -> list[str]:
    """Serialize a ticket as a CSV data row."""
    return [
        str(ticket.id),
        ticket.title,
        ticket.description,
        ticket.priority,
        ticket.status,
        ticket.assigned_to.email if ticket.assigned_to_id else "",
        ticket.created_by.email,
        to_api_datetime(ticket.created_at),
        to_api_datetime(ticket.updated_at),
    ]


def iter_ticket_csv_rows(*, queryset: QuerySet[Ticket]) -> Iterator[str]:
    """
    Stream CSV content for the given ticket queryset.

    Uses ``iterator()`` to avoid loading the full result set into memory.
    """
    writer = csv.writer(_CSVStream())
    yield writer.writerow(CSV_HEADERS)

    export_queryset = queryset.select_related("created_by", "assigned_to")
    for ticket in export_queryset.iterator(chunk_size=500):
        yield writer.writerow(ticket_to_csv_row(ticket))
