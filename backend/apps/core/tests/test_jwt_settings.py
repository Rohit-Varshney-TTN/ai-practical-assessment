from __future__ import annotations

import os
from datetime import timedelta
from unittest.mock import patch

import pytest
from django.conf import settings
from django.test import SimpleTestCase
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient

from config.jwt import jwt_authentication_classes, simple_jwt_settings


class SimpleJWTSettingsTests(SimpleTestCase):
    def test_default_access_and_refresh_lifetimes(self) -> None:
        jwt_settings = simple_jwt_settings(signing_key="test-signing-key")

        self.assertEqual(jwt_settings["ACCESS_TOKEN_LIFETIME"], timedelta(minutes=15))
        self.assertEqual(jwt_settings["REFRESH_TOKEN_LIFETIME"], timedelta(days=7))

    def test_lifetimes_read_from_environment(self) -> None:
        env = {
            "JWT_ACCESS_TOKEN_LIFETIME_MINUTES": "30",
            "JWT_REFRESH_TOKEN_LIFETIME_DAYS": "14",
        }
        with patch.dict(os.environ, env, clear=False):
            jwt_settings = simple_jwt_settings(signing_key="test-signing-key")

        self.assertEqual(jwt_settings["ACCESS_TOKEN_LIFETIME"], timedelta(minutes=30))
        self.assertEqual(jwt_settings["REFRESH_TOKEN_LIFETIME"], timedelta(days=14))

    def test_jwt_is_primary_authentication_class(self) -> None:
        auth_classes = settings.REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"]
        self.assertEqual(auth_classes[0], jwt_authentication_classes()[0])

    def test_simple_jwt_uses_bearer_header_and_hs256(self) -> None:
        jwt_settings = simple_jwt_settings(signing_key="test-signing-key")

        self.assertEqual(jwt_settings["AUTH_HEADER_TYPES"], ("Bearer",))
        self.assertEqual(jwt_settings["ALGORITHM"], "HS256")
        self.assertEqual(jwt_settings["SIGNING_KEY"], "test-signing-key")


@pytest.mark.django_db
def test_protected_endpoint_accepts_valid_jwt(api_client: APIClient, alice) -> None:
    from rest_framework_simplejwt.tokens import RefreshToken

    refresh = RefreshToken.for_user(alice)
    api_client.credentials(HTTP_AUTHORIZATION=f"Bearer {refresh.access_token}")

    response = api_client.get(reverse("ticket-list"))

    assert response.status_code == status.HTTP_200_OK


@pytest.mark.django_db
def test_protected_endpoint_rejects_missing_token(api_client: APIClient) -> None:
    response = api_client.get(reverse("ticket-list"))

    assert response.status_code == status.HTTP_401_UNAUTHORIZED
    assert response.data["error"]["code"] == "AUTHENTICATION_REQUIRED"
