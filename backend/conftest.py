"""Shared pytest fixtures for the backend test suite."""

from __future__ import annotations

import pytest
from rest_framework.test import APIClient

from apps.users.models import User

ALICE_EMAIL = "alice@company.com"
BOB_EMAIL = "bob@company.com"
DEFAULT_PASSWORD = "ChangeMe123!"


@pytest.fixture
def api_client() -> APIClient:
    return APIClient()


@pytest.fixture
def alice(db) -> User:
    return User.objects.create_user(
        email=ALICE_EMAIL,
        password=DEFAULT_PASSWORD,
        first_name="Alice",
        last_name="Johnson",
    )


@pytest.fixture
def bob(db) -> User:
    return User.objects.create_user(
        email=BOB_EMAIL,
        password=DEFAULT_PASSWORD,
        first_name="Bob",
        last_name="Smith",
    )


@pytest.fixture
def inactive_user(db) -> User:
    return User.objects.create_user(
        email="inactive@company.com",
        password=DEFAULT_PASSWORD,
        first_name="Inactive",
        last_name="User",
        is_active=False,
    )


@pytest.fixture
def auth_client(api_client: APIClient, alice: User) -> APIClient:
    api_client.force_authenticate(user=alice)
    return api_client


@pytest.fixture
def jwt_client(api_client: APIClient, alice: User) -> APIClient:
    """API client authenticated with a JWT access token (Bearer header)."""
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(alice)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")
    return api_client
