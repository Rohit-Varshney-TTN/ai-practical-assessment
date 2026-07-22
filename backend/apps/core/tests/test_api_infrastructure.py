from __future__ import annotations

from django.test import SimpleTestCase

from apps.core.api.pagination import StandardPagination
from apps.core.api.responses import build_error_payload, error_response
from apps.core.constants import DEFAULT_PAGE_SIZE, MAX_PAGE_SIZE


class ApiInfrastructureTests(SimpleTestCase):
    def test_standard_pagination_defaults(self) -> None:
        pagination = StandardPagination()
        self.assertEqual(pagination.page_size, DEFAULT_PAGE_SIZE)
        self.assertEqual(pagination.max_page_size, MAX_PAGE_SIZE)

    def test_error_response_envelope(self) -> None:
        response = error_response(
            code="VALIDATION_ERROR",
            message="Invalid input.",
            status_code=400,
            request_id="req-123",
        )
        payload = build_error_payload(
            code="VALIDATION_ERROR",
            message="Invalid input.",
            request_id="req-123",
        )

        self.assertEqual(response.status_code, 400)
        self.assertEqual(response.data, payload)
        self.assertEqual(payload["error"]["request_id"], "req-123")
