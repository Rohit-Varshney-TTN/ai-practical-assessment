"""Tests for provider error mapping."""

from __future__ import annotations

import asyncio
import unittest

from apps.ai_assistant.exceptions import (
    LLMRateLimitError,
    LLMRequestTimeoutError,
    LLMUnavailableError,
)
from apps.ai_assistant.llm.mapping import map_provider_exception


class MapProviderExceptionTests(unittest.TestCase):
    def test_maps_timeout(self) -> None:
        mapped = map_provider_exception(asyncio.TimeoutError())
        self.assertIsInstance(mapped, LLMRequestTimeoutError)
        self.assertNotIn("TimeoutError", mapped.user_message)

    def test_maps_rate_limit_status(self) -> None:
        class Err(Exception):
            status_code = 429

        mapped = map_provider_exception(Err("too many"))
        self.assertIsInstance(mapped, LLMRateLimitError)

    def test_maps_invalid_api_key(self) -> None:
        mapped = map_provider_exception(Exception("401 API key not valid"))
        self.assertIsInstance(mapped, LLMUnavailableError)

    def test_generic_failure_is_unavailable_not_raw_message(self) -> None:
        mapped = map_provider_exception(Exception("secret provider detail xyz"))
        self.assertIsInstance(mapped, LLMUnavailableError)
        self.assertNotIn("secret provider detail", mapped.user_message)