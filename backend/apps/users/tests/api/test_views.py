from __future__ import annotations

import pytest
from django.urls import reverse
from rest_framework import status

from apps.comments.models import Comment
from apps.core.exceptions import ErrorCode
from apps.tickets.services import create_ticket


@pytest.mark.django_db
class TestUserListAPI:
    def test_list_users_requires_authentication(self, api_client) -> None:
        response = api_client.get(reverse("user-list"))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED

    def test_list_users_returns_active_users_only(
        self,
        auth_client,
        alice,
        bob,
        inactive_user,
    ) -> None:
        response = auth_client.get(reverse("user-list"))

        assert response.status_code == status.HTTP_200_OK
        emails = {item["email"] for item in response.data["results"]}
        assert alice.email in emails
        assert bob.email in emails
        assert inactive_user.email not in emails

    def test_list_users_is_paginated(self, auth_client, alice) -> None:
        response = auth_client.get(reverse("user-list"), {"page_size": 1})

        assert response.status_code == status.HTTP_200_OK
        assert "count" in response.data
        assert "results" in response.data
        assert len(response.data["results"]) == 1

    def test_list_users_serializes_summary_fields(self, auth_client, alice) -> None:
        response = auth_client.get(reverse("user-list"))

        alice_data = next(
            item for item in response.data["results"] if item["email"] == alice.email
        )
        assert set(alice_data.keys()) == {"id", "email", "first_name", "last_name"}
        assert alice_data["first_name"] == "Alice"
