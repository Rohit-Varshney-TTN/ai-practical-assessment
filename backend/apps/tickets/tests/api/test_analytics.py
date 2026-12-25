from __future__ import annotations

from datetime import timedelta

from django.urls import reverse
from django.utils import timezone
from rest_framework import status
from rest_framework.test import APITestCase

from apps.core.enums import TicketPriority, TicketStatus
from apps.core.exceptions import ErrorCode
from apps.tickets.services import change_ticket_status, create_ticket
from apps.users.models import User


class TicketAnalyticsAPITests(APITestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )

    def setUp(self) -> None:
        self.client.force_authenticate(user=self.alice)
        self.url = reverse("ticket-analytics")

    def test_analytics_requires_authentication(self) -> None:
        self.client.force_authenticate(user=None)
        response = self.client.get(self.url)
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.assertEqual(response.data["error"]["code"], ErrorCode.AUTHENTICATION_REQUIRED)

    def test_analytics_returns_kpis_and_breakdowns(self) -> None:
        create_ticket(
            title="Open ticket",
            description="Open description.",
            created_by=self.alice,
            priority=TicketPriority.HIGH,
        )
        resolved = create_ticket(
            title="Resolved ticket",
            description="Resolved description.",
            created_by=self.alice,
            priority=TicketPriority.CRITICAL,
        )
        change_ticket_status(ticket_id=resolved.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=resolved.id, status=TicketStatus.RESOLVED)

        today = timezone.localdate()
        start = (today - timedelta(days=6)).isoformat()
        end = today.isoformat()

        response = self.client.get(
            self.url,
            {"start_date": start, "end_date": end, "granularity": "day"},
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["kpis"]["total_tickets"], 2)
        self.assertEqual(response.data["kpis"]["open_in_progress"], 1)
        self.assertEqual(response.data["kpis"]["resolved_closed"], 1)
        self.assertEqual(response.data["kpis"]["high_critical"], 2)
        self.assertIsNotNone(response.data["kpis"]["avg_resolution_seconds"])
        self.assertEqual(len(response.data["by_status"]), 5)
        self.assertEqual(len(response.data["by_priority"]), 4)
        self.assertGreaterEqual(len(response.data["tickets_over_time"]), 1)
        self.assertGreaterEqual(len(response.data["urgent_tickets"]), 1)

    def test_analytics_validates_custom_range_requires_both_dates(self) -> None:
        response = self.client.get(self.url, {"start_date": "2026-01-01"})
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(response.data["error"]["code"], ErrorCode.VALIDATION_ERROR)

    def test_analytics_filters_by_status(self) -> None:
        create_ticket(
            title="Open only",
            description="Description.",
            created_by=self.alice,
        )
        closed = create_ticket(
            title="Closed ticket",
            description="Description.",
            created_by=self.alice,
        )
        change_ticket_status(ticket_id=closed.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=closed.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=closed.id, status=TicketStatus.CLOSED)

        today = timezone.localdate()
        response = self.client.get(
            self.url,
            {
                "start_date": (today - timedelta(days=6)).isoformat(),
                "end_date": today.isoformat(),
                "status": TicketStatus.OPEN,
            },
        )

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["kpis"]["total_tickets"], 1)