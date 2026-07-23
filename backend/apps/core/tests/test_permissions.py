"""Tests for reusable API permission classes."""

from __future__ import annotations

import pytest
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.exceptions import ErrorCode
from apps.tickets.services import create_ticket


@pytest.mark.django_db
class TestTicketEndpointPermissions:
    def test_list_requires_authentication(self, api_client: APIClient) -> None:
        response = api_client.get(reverse("ticket-list"))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED

    def test_list_rejects_inactive_user(
        self,
        api_client: APIClient,
        inactive_user,
    ) -> None:
        api_client.force_authenticate(user=inactive_user)

        response = api_client.get(reverse("ticket-list"))

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.data["error"]["code"] == ErrorCode.PERMISSION_DENIED

    def test_list_allows_active_authenticated_user(
        self,
        auth_client: APIClient,
        alice,
    ) -> None:
        create_ticket(
            title="Permission test ticket",
            description="Visible to authenticated users.",
            created_by=alice,
        )

        response = auth_client.get(reverse("ticket-list"))

        assert response.status_code == status.HTTP_200_OK

    def test_retrieve_requires_authentication(
        self,
        api_client: APIClient,
        alice,
    ) -> None:
        ticket = create_ticket(
            title="Protected ticket",
            description="Detail access test.",
            created_by=alice,
        )

        response = api_client.get(reverse("ticket-detail", kwargs={"pk": ticket.id}))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED

    def test_retrieve_allows_any_active_user(
        self,
        auth_client: APIClient,
        alice,
        bob,
    ) -> None:
        ticket = create_ticket(
            title="Bob's ticket",
            description="Alice may view under the flat model.",
            created_by=bob,
        )

        response = auth_client.get(reverse("ticket-detail", kwargs={"pk": ticket.id}))

        assert response.status_code == status.HTTP_200_OK
        assert response.data["id"] == str(ticket.id)


@pytest.mark.django_db
class TestCommentEndpointPermissions:
    def test_list_requires_authentication(
        self,
        api_client: APIClient,
        alice,
    ) -> None:
        ticket = create_ticket(
            title="Comment permissions",
            description="Nested comment auth test.",
            created_by=alice,
        )

        response = api_client.get(
            reverse("ticket-comment-list", kwargs={"ticket_pk": ticket.id})
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED

    def test_create_requires_authentication(
        self,
        api_client: APIClient,
        alice,
    ) -> None:
        ticket = create_ticket(
            title="Comment create auth",
            description="Nested comment create auth test.",
            created_by=alice,
        )

        response = api_client.post(
            reverse("ticket-comment-list", kwargs={"ticket_pk": ticket.id}),
            {"message": "Should not be created."},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED

    def test_create_rejects_inactive_user(
        self,
        api_client: APIClient,
        inactive_user,
        alice,
    ) -> None:
        ticket = create_ticket(
            title="Inactive comment attempt",
            description="Inactive user comment test.",
            created_by=alice,
        )
        api_client.force_authenticate(user=inactive_user)

        response = api_client.post(
            reverse("ticket-comment-list", kwargs={"ticket_pk": ticket.id}),
            {"message": "Should not be created."},
            format="json",
        )

        assert response.status_code == status.HTTP_403_FORBIDDEN
        assert response.data["error"]["code"] == ErrorCode.PERMISSION_DENIED


@pytest.mark.django_db
class TestPublicAuthenticationEndpoints:
    def test_login_remains_public(self, api_client: APIClient, alice) -> None:
        response = api_client.post(
            reverse("auth-login"),
            {"email": alice.email, "password": "ChangeMe123!"},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

    def test_refresh_remains_public(self, api_client: APIClient, alice) -> None:
        login_response = api_client.post(
            reverse("auth-login"),
            {"email": alice.email, "password": "ChangeMe123!"},
            format="json",
        )

        response = api_client.post(
            reverse("auth-token-refresh"),
            {"refresh": login_response.data["refresh"]},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK

    def test_logout_remains_public(self, api_client: APIClient, alice) -> None:
        login_response = api_client.post(
            reverse("auth-login"),
            {"email": alice.email, "password": "ChangeMe123!"},
            format="json",
        )

        response = api_client.post(
            reverse("auth-logout"),
            {"refresh": login_response.data["refresh"]},
            format="json",
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT

    def test_profile_requires_authentication(self, api_client: APIClient) -> None:
        response = api_client.get(reverse("auth-me"))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED


@pytest.mark.django_db
class TestHealthEndpointPermissions:
    def test_liveness_remains_public(self, api_client: APIClient) -> None:
        response = api_client.get(reverse("health-liveness"))

        assert response.status_code == status.HTTP_200_OK

    def test_readiness_remains_public(self, api_client: APIClient) -> None:
        response = api_client.get(reverse("health-readiness"))

        assert response.status_code == status.HTTP_200_OK
