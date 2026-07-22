from __future__ import annotations

from types import SimpleNamespace

from django.test import SimpleTestCase
from rest_framework.exceptions import MethodNotAllowed, NotFound, ValidationError

from apps.core.api.exception_handler import custom_exception_handler
from apps.core.exceptions import ApplicationError, ErrorCode, NotFoundError


class ExceptionHandlerTests(SimpleTestCase):
    def _context(self, request_id: str = "test-request-id") -> dict:
        return {"request": SimpleNamespace(request_id=request_id)}

    def test_maps_application_error_to_envelope(self) -> None:
        exc = NotFoundError(message="Ticket not found.")
        response = custom_exception_handler(exc, self._context())

        assert response is not None
        assert response.status_code == 404
        assert response.data["error"]["code"] == ErrorCode.NOT_FOUND
        assert response.data["error"]["message"] == "Ticket not found."
        assert response.data["error"]["request_id"] == "test-request-id"

    def test_maps_drf_validation_error_to_envelope(self) -> None:
        exc = ValidationError({"email": ["Enter a valid email address."]})
        response = custom_exception_handler(exc, self._context())

        assert response is not None
        assert response.status_code == 400
        assert response.data["error"]["code"] == ErrorCode.VALIDATION_ERROR
        assert response.data["error"]["details"][0]["field"] == "email"

    def test_maps_drf_not_found_to_envelope(self) -> None:
        response = custom_exception_handler(NotFound(), self._context())

        assert response is not None
        assert response.status_code == 404
        assert response.data["error"]["code"] == ErrorCode.NOT_FOUND

    def test_fallback_uses_exception_default_code_not_validation(self) -> None:
        response = custom_exception_handler(MethodNotAllowed("DELETE"), self._context())

        assert response is not None
        assert response.status_code == 405
        assert response.data["error"]["code"] == "METHOD_NOT_ALLOWED"

    def test_maps_unhandled_exception_to_internal_error(self) -> None:
        response = custom_exception_handler(RuntimeError("boom"), self._context())

        assert response is not None
        assert response.status_code == 500
        assert response.data["error"]["code"] == ErrorCode.INTERNAL_ERROR

    def test_custom_application_error_status_code(self) -> None:
        class CustomError(ApplicationError):
            default_code = "CUSTOM"
            status_code = 418

        response = custom_exception_handler(CustomError(), self._context())

        assert response is not None
        assert response.status_code == 418
        assert response.data["error"]["code"] == "CUSTOM"
