from __future__ import annotations

import csv
import io

from django.test import TestCase

from apps.core.enums import TicketPriority
from apps.tickets.models import Ticket
from apps.tickets.services.export import CSV_HEADERS, iter_ticket_csv_rows
from apps.users.models import User


class TicketExportServiceTests(TestCase):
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
        cls.ticket = Ticket.objects.create(
            title="VPN outage",
            description="Cannot connect.",
            priority=TicketPriority.HIGH,
            created_by=cls.alice,
            assigned_to=cls.bob,
        )

    def test_iter_ticket_csv_rows_streams_header_and_data(self) -> None:
        content = "".join(iter_ticket_csv_rows(queryset=Ticket.objects.all()))
        rows = list(csv.reader(io.StringIO(content)))

        self.assertEqual(rows[0], list(CSV_HEADERS))
        self.assertEqual(rows[1][1], "VPN outage")
        self.assertEqual(rows[1][5], "bob@company.com")
        self.assertEqual(rows[1][6], "alice@company.com")
        self.assertRegex(rows[1][7], r"^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$")
