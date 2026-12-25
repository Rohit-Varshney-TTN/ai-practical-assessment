"""Server-side confirmation tokens for consequential MCP operations."""

from __future__ import annotations

import hashlib
import json
import logging
import secrets
from typing import Any
from uuid import UUID

from django.core.cache import cache

from apps.ai_assistant.mcp.exceptions import MCPConfirmationError

logger = logging.getLogger("apps.ai_assistant.mcp.confirmation")

CACHE_PREFIX = "mcp:confirm:"
DEFAULT_TTL_SECONDS = 300


class ConfirmationStore:
    """Issue and consume single-use confirmation tokens bound to a user and payload."""

    def __init__(self, *, ttl_seconds: int = DEFAULT_TTL_SECONDS) -> None:
        self._ttl = ttl_seconds

    def issue(
        self,
        *,
        user_id: UUID,
        operation: str,
        payload: dict[str, Any],
    ) -> tuple[str, str]:
        """Return ``(token, payload_fingerprint)``."""
        fingerprint = _fingerprint(payload)
        token = secrets.token_urlsafe(32)
        cache.set(
            self._key(token),
            {
                "user_id": str(user_id),
                "operation": operation,
                "payload": payload,
                "fingerprint": fingerprint,
            },
            timeout=self._ttl,
        )
        logger.info("mcp_confirmation_issued operation=%s", operation)
        return token, fingerprint

    def validate(self, *, user_id: UUID, token: str, operation: str) -> None:
        """Ensure a token exists, is unexpired, and belongs to the user (no consumption)."""
        cached = cache.get(self._key(token))
        if not cached:
            raise MCPConfirmationError("Confirmation expired or invalid.")
        if cached.get("user_id") != str(user_id):
            raise MCPConfirmationError("Confirmation does not belong to the current user.")
        if cached.get("operation") != operation:
            raise MCPConfirmationError("Confirmation operation mismatch.")

    def consume(
        self,
        *,
        user_id: UUID,
        token: str,
        operation: str,
        payload: dict[str, Any],
    ) -> dict[str, Any]:
        self.validate(user_id=user_id, token=token, operation=operation)
        cached = cache.get(self._key(token))
        assert cached is not None
        if cached.get("fingerprint") != _fingerprint(payload):
            raise MCPConfirmationError("Confirmation payload mismatch.")

        cache.delete(self._key(token))
        return dict(cached["payload"])

    def ttl_seconds(self) -> int:
        return self._ttl

    def _key(self, token: str) -> str:
        return f"{CACHE_PREFIX}{token}"


def _fingerprint(payload: dict[str, Any]) -> str:
    encoded = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(encoded.encode("utf-8")).hexdigest()