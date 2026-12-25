"""Rate limits for assistant endpoints."""

from __future__ import annotations

from rest_framework.throttling import SimpleRateThrottle


class AssistantUserRateThrottle(SimpleRateThrottle):
    """Per-user throttle for chat and confirmation (limits abuse cost)."""

    scope = "assistant"

    def get_cache_key(self, request, view) -> str | None:  # noqa: ANN001
        if not request.user or not request.user.is_authenticated:
            return None
        return f"assistant-throttle:{request.user.pk}"