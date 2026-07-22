from __future__ import annotations

import pytest
from django.urls import reverse
from rest_framework import status

from apps.core.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE
from apps.tickets.services import create_ticket


@pytest.mark.django_db
class TestTicketListPagination:
    def test_list_tickets_supports_page_size(self, auth_client, alice) -> None:
        for index in range(3):
            create_ticket(
                title=f"Ticket {index}",
                description=f"Description {index}.",
                created_by=alice,
            )

        response = auth_client.get(reverse("ticket-list"), {"page_size": 2})

        assert response.status_code == status.HTTP_200_OK
        assert response.data["count"] == 3
        assert len(response.data["results"]) == 2
        assert response.data["next"] is not None
        assert response.data["previous"] is None

    def test_list_tickets_second_page(self, auth_client, alice) -> None:
        for index in range(3):
            create_ticket(
                title=f"Paged ticket {index}",
                description="Description.",
                created_by=alice,
            )

        response = auth_client.get(reverse("ticket-list"), {"page": 2, "page_size": 2})

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == 1
        assert response.data["previous"] is not None

    def test_list_tickets_caps_page_size_at_maximum(self, auth_client, alice) -> None:
        for _ in range(MAX_PAGE_SIZE + 5):
            create_ticket(
                title="Capped page ticket",
                description="Description.",
                created_by=alice,
            )

        response = auth_client.get(
            reverse("ticket-list"),
            {"page_size": MAX_PAGE_SIZE + 50},
        )

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == MAX_PAGE_SIZE
        assert response.data["count"] == MAX_PAGE_SIZE + 5

    def test_list_tickets_defaults_to_standard_page_size(self, auth_client, alice) -> None:
        for _ in range(DEFAULT_PAGE_SIZE + 1):
            create_ticket(
                title="Default page ticket",
                description="Description.",
                created_by=alice,
            )

        response = auth_client.get(reverse("ticket-list"))

        assert response.status_code == status.HTTP_200_OK
        assert len(response.data["results"]) == DEFAULT_PAGE_SIZE
        assert response.data["count"] == DEFAULT_PAGE_SIZE + 1
