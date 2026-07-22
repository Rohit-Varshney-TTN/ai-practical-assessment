from __future__ import annotations

from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase


class HealthEndpointTests(APITestCase):
    """Health probes must respond without authentication (used by Docker)."""

    def test_liveness_returns_ok_without_auth(self) -> None:
        response = self.client.get(reverse("health-liveness"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"status": "ok"})

    def test_readiness_reports_database_ok_without_auth(self) -> None:
        response = self.client.get(reverse("health-readiness"))

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data, {"status": "ok", "database": "ok"})
