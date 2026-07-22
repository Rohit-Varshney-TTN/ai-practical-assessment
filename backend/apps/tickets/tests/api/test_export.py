from __future__ import annotations

import csv
import io
from datetime import UTC, datetime

from django.urls import reverse
from django.utils import timezone as django_tz
from rest_framework import status
from rest_framework.test import APITestCase

from apps.core.enums import TicketPriority, TicketStatus
from apps.core.exceptions import ErrorCode
from apps.tickets.services import create_ticket, export_filename
from apps.tickets.services.export import CSV_HEADERS
from apps.users.models import User


class TicketExportAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )
        cls.bob = User.objects.create_user(
            email="bob@company.com",
            password="ChangeMe123!",
            first_name="Bob",
            last_name="Smith",
        )

    def setUp(self) -> None:
        self.client.force_authenticate(user=self.alice)

    def _parse_csv(self, response) -> list[list[str]]:
        body = b"".join(response.streaming_content)
        return list(csv.reader(io.StringIO(body.decode("utf-8"))))

    def test_export_requires_authentication(self) -> None:
        self.client.force_authenticate(user=None)

        response = self.client.get(reverse("ticket-export"))

        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data["error"]["code"], ErrorCode.AUTHENTICATION_REQUIRED)

    def test_export_includes_only_authenticated_users_created_tickets(self) -> None:
        create_ticket(
            title="Alice ticket",
            description="Created by Alice.",
            created_by=self.alice,
        )
        create_ticket(
            title="Bob ticket",
            description="Created by Bob.",
            created_by=self.bob,
            assignee_id=self.alice.id,
        )

        response = self.client.get(reverse("ticket-export"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        rows = self._parse_csv(response)
        self.assertEqual(rows[0], list(CSV_HEADERS))
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], "Alice ticket")
        self.assertEqual(rows[1][6], "alice@company.com")

    def test_export_respects_status_filter(self) -> None:
        create_ticket(
            title="Open ticket",
            description="Open.",
            created_by=self.alice,
        )
        closed = create_ticket(
            title="Closed ticket",
            description="Closed.",
            created_by=self.alice,
        )
        from apps.tickets.services import change_ticket_status

        change_ticket_status(ticket_id=closed.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=closed.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=closed.id, status=TicketStatus.CLOSED)

        response = self.client.get(reverse("ticket-export"), {"status": TicketStatus.OPEN})

        rows = self._parse_csv(response)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], "Open ticket")
        self.assertEqual(rows[1][4], TicketStatus.OPEN)

    def test_export_respects_search_filter(self) -> None:
        create_ticket(
            title="VPN outage",
            description="Network issue.",
            created_by=self.alice,
        )
        create_ticket(
            title="Printer issue",
            description="Paper jam.",
            created_by=self.alice,
        )

        response = self.client.get(reverse("ticket-export"), {"search": "vpn"})

        rows = self._parse_csv(response)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[1][1], "VPN outage")

    def test_export_cannot_expand_scope_with_created_by_filter(self) -> None:
        create_ticket(
            title="Alice ticket",
            description="Created by Alice.",
            created_by=self.alice,
        )
        create_ticket(
            title="Bob ticket",
            description="Created by Bob.",
            created_by=self.bob,
        )

        response = self.client.get(
            reverse("ticket-export"),
            {"created_by": str(self.bob.id)},
        )

        rows = self._parse_csv(response)
        self.assertEqual(len(rows), 1)

    def test_export_returns_headers_when_user_has_no_created_tickets(self) -> None:
        self.client.force_authenticate(user=self.bob)

        response = self.client.get(reverse("ticket-export"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        rows = self._parse_csv(response)
        self.assertEqual(rows, [list(CSV_HEADERS)])

    def test_export_sets_csv_response_headers(self) -> None:
        create_ticket(
            title="Alice ticket",
            description="Created by Alice.",
            created_by=self.alice,
        )

        response = self.client.get(reverse("ticket-export"))

        self.assertEqual(response["Content-Type"], "text/csv")
        self.assertIn(
            f'filename="{export_filename(exported_at=django_tz.now())}"',
            response["Content-Disposition"],
        )

    def test_export_reflects_current_field_values(self) -> None:
        ticket = create_ticket(
            title="Original title",
            description="Original description.",
            created_by=self.alice,
            priority=TicketPriority.LOW,
        )
        self.client.patch(
            reverse("ticket-detail", kwargs={"pk": ticket.id}),
            {"title": "Updated title", "priority": TicketPriority.CRITICAL},
            format="json",
        )

        response = self.client.get(reverse("ticket-export"))

        rows = self._parse_csv(response)
        self.assertEqual(rows[1][1], "Updated title")
        self.assertEqual(rows[1][3], TicketPriority.CRITICAL)

    def test_export_filename_uses_utc_date(self) -> None:
        exported_at = datetime(2026, 7, 20, 15, 30, tzinfo=UTC)
        self.assertEqual(export_filename(exported_at=exported_at), "my-tickets-2026-07-20.csv")
