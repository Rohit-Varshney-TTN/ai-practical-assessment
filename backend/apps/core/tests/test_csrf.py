from __future__ import annotations

from django.test import override_settings
from django.urls import reverse
from rest_framework import status
from rest_framework.test import APIClient, APITestCase

from apps.users.models import User


@override_settings(
    CSRF_TRUSTED_ORIGINS=["http://testserver"],
    CORS_ALLOWED_ORIGINS=["http://testserver"],
)
class CSRFTokenEndpointTests(APITestCase):
    def test_csrf_endpoint_returns_token_without_auth(self) -> None:
        response = self.client.get(reverse("auth-csrf"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn("csrfToken", response.data)
        self.assertTrue(response.data["csrfToken"])


@override_settings(
    CSRF_TRUSTED_ORIGINS=["http://testserver"],
    CORS_ALLOWED_ORIGINS=["http://testserver"],
)
class SessionAuthCSRFIntegrationTests(APITestCase):
    @classmethod
    def setUpTestData(cls) -> None:
        cls.alice = User.objects.create_user(
            email="alice@company.com",
            password="ChangeMe123!",
            first_name="Alice",
            last_name="Johnson",
        )

    def setUp(self) -> None:
        self.client = APIClient(enforce_csrf_checks=True)

    def test_create_ticket_requires_csrf_token_with_session_auth(self) -> None:
        self.client.login(email="alice@company.com", password="ChangeMe123!")

        response_without_csrf = self.client.post(
            reverse("ticket-list"),
            {"title": "No CSRF", "description": "Should fail."},
            format="json",
        )

        self.assertEqual(response_without_csrf.status_code, status.HTTP_403_FORBIDDEN)

        csrf_response = self.client.get(reverse("auth-csrf"))
        csrf_token = csrf_response.data["csrfToken"]

        response_with_csrf = self.client.post(
            reverse("ticket-list"),
            {"title": "With CSRF", "description": "Should succeed."},
            format="json",
            HTTP_X_CSRFTOKEN=csrf_token,
        )

        self.assertEqual(response_with_csrf.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response_with_csrf.data["title"], "With CSRF")
