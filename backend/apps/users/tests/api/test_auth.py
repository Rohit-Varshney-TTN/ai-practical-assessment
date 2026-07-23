from __future__ import annotations

import pytest
from django.conf import settings
from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from apps.core.exceptions import ErrorCode
from apps.users.services import authenticate_user, issue_token_pair

DEFAULT_PASSWORD = "ChangeMe123!"


@pytest.mark.django_db
class TestLoginAPI:
    def test_login_returns_tokens_and_user(self, api_client: APIClient, alice) -> None:
        response = api_client.post(
            reverse("auth-login"),
            {"email": alice.email, "password": DEFAULT_PASSWORD},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert "refresh" in response.data
        assert response.data["user"] == {
            "id": str(alice.id),
            "email": alice.email,
            "first_name": alice.first_name,
            "last_name": alice.last_name,
        }

    def test_login_rejects_missing_fields(self, api_client: APIClient) -> None:
        response = api_client.post(reverse("auth-login"), {}, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == ErrorCode.VALIDATION_ERROR

    def test_login_rejects_invalid_credentials(self, api_client: APIClient, alice) -> None:
        response = api_client.post(
            reverse("auth-login"),
            {"email": alice.email, "password": "wrong-password"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_FAILED
        assert response.data["error"]["message"] == "Invalid email or password."

    def test_login_rejects_inactive_user(self, api_client: APIClient, inactive_user) -> None:
        response = api_client.post(
            reverse("auth-login"),
            {"email": inactive_user.email, "password": DEFAULT_PASSWORD},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_FAILED


@pytest.mark.django_db
class TestTokenRefreshAPI:
    def test_refresh_returns_new_access_token(self, api_client: APIClient, alice) -> None:
        tokens = issue_token_pair(user=alice)

        response = api_client.post(
            reverse("auth-token-refresh"),
            {"refresh": tokens["refresh"]},
            format="json",
        )

        assert response.status_code == status.HTTP_200_OK
        assert "access" in response.data
        assert response.data["access"] != tokens["access"]

    def test_refresh_rejects_missing_token(self, api_client: APIClient) -> None:
        response = api_client.post(reverse("auth-token-refresh"), {}, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == ErrorCode.VALIDATION_ERROR

    def test_refresh_rejects_invalid_token(self, api_client: APIClient) -> None:
        response = api_client.post(
            reverse("auth-token-refresh"),
            {"refresh": "not-a-valid-token"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED


@pytest.mark.django_db
class TestLogoutAPI:
    def test_logout_returns_no_content(self, api_client: APIClient, alice) -> None:
        tokens = issue_token_pair(user=alice)

        response = api_client.post(
            reverse("auth-logout"),
            {"refresh": tokens["refresh"]},
            format="json",
        )

        assert response.status_code == status.HTTP_204_NO_CONTENT
        assert response.data is None

    def test_logout_rejects_missing_token(self, api_client: APIClient) -> None:
        response = api_client.post(reverse("auth-logout"), {}, format="json")

        assert response.status_code == status.HTTP_400_BAD_REQUEST
        assert response.data["error"]["code"] == ErrorCode.VALIDATION_ERROR

    def test_logout_rejects_invalid_token(self, api_client: APIClient) -> None:
        response = api_client.post(
            reverse("auth-logout"),
            {"refresh": "not-a-valid-token"},
            format="json",
        )

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED

    @override_settings(
        SIMPLE_JWT={
            **settings.SIMPLE_JWT,
            "BLACKLIST_AFTER_ROTATION": True,
            "ROTATE_REFRESH_TOKENS": True,
        },
    )
    def test_logout_blacklists_refresh_token(self, api_client: APIClient, alice) -> None:
        tokens = issue_token_pair(user=alice)

        logout_response = api_client.post(
            reverse("auth-logout"),
            {"refresh": tokens["refresh"]},
            format="json",
        )
        assert logout_response.status_code == status.HTTP_204_NO_CONTENT

        refresh_response = api_client.post(
            reverse("auth-token-refresh"),
            {"refresh": tokens["refresh"]},
            format="json",
        )
        assert refresh_response.status_code == status.HTTP_401_UNAUTHORIZED
        assert refresh_response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED


@pytest.mark.django_db
class TestCurrentUserProfileAPI:
    def test_profile_returns_authenticated_user(self, jwt_client: APIClient, alice) -> None:
        response = jwt_client.get(reverse("auth-me"))

        assert response.status_code == status.HTTP_200_OK
        assert response.data == {
            "id": str(alice.id),
            "email": alice.email,
            "first_name": alice.first_name,
            "last_name": alice.last_name,
        }

    def test_profile_requires_authentication(self, api_client: APIClient) -> None:
        response = api_client.get(reverse("auth-me"))

        assert response.status_code == status.HTTP_401_UNAUTHORIZED
        assert response.data["error"]["code"] == ErrorCode.AUTHENTICATION_REQUIRED


@pytest.mark.django_db
class TestAuthServices:
    def test_authenticate_user_returns_active_user(self, alice) -> None:
        user = authenticate_user(email=alice.email, password=DEFAULT_PASSWORD)

        assert user.id == alice.id

    def test_authenticate_user_rejects_invalid_password(self, alice) -> None:
        from apps.core.exceptions import AuthenticationFailedError

        with pytest.raises(AuthenticationFailedError):
            authenticate_user(email=alice.email, password="wrong-password")

    def test_issue_token_pair_returns_access_and_refresh(self, alice) -> None:
        tokens = issue_token_pair(user=alice)

        assert set(tokens.keys()) == {"access", "refresh"}
        assert tokens["access"]
        assert tokens["refresh"]
