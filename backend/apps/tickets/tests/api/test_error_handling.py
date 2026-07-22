from __future__ import annotations

import uuid

import pytest
from django.urls import reverse
from rest_framework import status

from apps.core.enums import TicketStatus
from apps.core.exceptions import ErrorCode
from apps.tickets.services import change_ticket_status, create_ticket


@pytest.mark.django_db
class TestTicketAPIErrorHandling:
    def test_update_closed_ticket_returns_not_editable(self, auth_client, alice) -> None:
        ticket = create_ticket(
            title="Closed ticket",
            description="Terminal ticket.",
            created_by=alice,
        )
        change_ticket_status(ticket_id=ticket.id, status=TicketStatus.IN_PROGRESS)
        change_ticket_status(ticket_id=ticket.id, status=TicketStatus.RESOLVED)
        change_ticket_status(ticket_id=ticket.id, status=TicketStatus.CLOSED)

        response = auth_client.patch(
            reverse("ticket-detail", kwargs={"pk": ticket.id}),
            {"title": "Should not update"},
            format="json",
        )

        assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY
        assert response.data["error"]["code"] == ErrorCode.TICKET_NOT_EDITABLE

    def test_update_ticket_rejects_empty_payload(self, auth_client, alice) -> None:
        ticket = create_ticket(
            title="Editable ticket",
            description="Description.",
            created_by=alice,
        )

        response = auth_client.patch(
            reverse("ticket-detail", kwargs={"pk": ticket.id}),
            {},
            format="json",
        )

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == ErrorCode.VALIDATION_ERROR

    def test_create_ticket_rejects_unknown_assignee(self, auth_client, alice) -> None:
        response = auth_client.post(
            reverse("ticket-list"),
            {
                "title": "Valid title",
                "description": "Valid description.",
                "assigned_user_id": str(uuid.uuid4()),
            },
            format="json",
        )

        assert response.status_code == status.HTTP_404_NOT_FOUND
        assert response.data["error"]["code"] == ErrorCode.NOT_FOUND

    def test_list_tickets_filters_by_title_and_description_params(
        self,
        auth_client,
        alice,
    ) -> None:
        create_ticket(
            title="Unique alpha title",
            description="Generic description.",
            created_by=alice,
        )
        create_ticket(
            title="Generic title",
            description="Unique beta description",
            created_by=alice,
        )

        title_response = auth_client.get(reverse("ticket-list"), {"title": "alpha"})
        description_response = auth_client.get(
            reverse("ticket-list"),
            {"description": "beta"},
        )

        assert title_response.data["count"] == 1
        assert title_response.data["results"][0]["title"] == "Unique alpha title"
        assert description_response.data["count"] == 1
        assert "beta" in description_response.data["results"][0]["description"].lower()
