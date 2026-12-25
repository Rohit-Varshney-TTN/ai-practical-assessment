"""Gemini LLM client unit tests with a mocked SDK."""

from __future__ import annotations

import asyncio
import unittest
from types import SimpleNamespace
from unittest.mock import AsyncMock, MagicMock, patch

from pydantic import SecretStr

from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.exceptions import (
    LLMInvalidResponseError,
    LLMRateLimitError,
    LLMRequestTimeoutError,
    LLMUnavailableError,
)
from apps.ai_assistant.llm.base import LLMMessage, LLMRequest
from apps.ai_assistant.llm.gemini_client import GeminiLLMClient


def _settings(**overrides) -> AssistantSettings:
    base = {
        "enabled": True,
        "llm_provider": "gemini",
        "llm_api_key": SecretStr("test-key"),
        "llm_model": "gemini-2.0-flash",
        "llm_timeout_seconds": 5.0,
        "llm_max_retries": 1,
        "llm_retry_backoff_seconds": 0.0,
    }
    base.update(overrides)
    return AssistantSettings.model_construct(**base)


class GeminiLLMClientTests(unittest.TestCase):
    def _mock_client(self, generate_content: AsyncMock) -> MagicMock:
        client = MagicMock()
        client.aio.models.generate_content = generate_content
        return client

    def test_successful_gemini_response(self) -> None:
        generate = AsyncMock(
            return_value=SimpleNamespace(
                text="Policy answer.",
                candidates=[SimpleNamespace(finish_reason="STOP")],
            ),
        )
        gemini = GeminiLLMClient(settings=_settings(), client=self._mock_client(generate))

        response = asyncio.run(
            gemini.acomplete(
                LLMRequest(messages=[LLMMessage(role="user", content="What is P1 SLA?")]),
            ),
        )
        self.assertEqual(response.content, "Policy answer.")
        self.assertEqual(response.model, "gemini-2.0-flash")
        generate.assert_awaited_once()

    def test_api_timeout(self) -> None:
        generate = AsyncMock(side_effect=asyncio.TimeoutError())
        gemini = GeminiLLMClient(settings=_settings(), client=self._mock_client(generate))

        with self.assertRaises(LLMRequestTimeoutError):
            asyncio.run(
                gemini.acomplete(
                    LLMRequest(messages=[LLMMessage(role="user", content="Hi")]),
                ),
            )

    def test_invalid_api_key_maps_to_unavailable(self) -> None:
        generate = AsyncMock(side_effect=Exception("401 API key not valid"))
        gemini = GeminiLLMClient(settings=_settings(), client=self._mock_client(generate))

        with self.assertRaises(LLMUnavailableError) as ctx:
            asyncio.run(
                gemini.acomplete(
                    LLMRequest(messages=[LLMMessage(role="user", content="Hi")]),
                ),
            )
        self.assertNotIn("API key not valid", ctx.exception.user_message)

    def test_rate_limit_retries_then_raises(self) -> None:
        generate = AsyncMock(side_effect=Exception("429 rate limit exceeded"))
        gemini = GeminiLLMClient(
            settings=_settings(llm_max_retries=1),
            client=self._mock_client(generate),
        )

        with self.assertRaises(LLMRateLimitError):
            asyncio.run(
                gemini.acomplete(
                    LLMRequest(messages=[LLMMessage(role="user", content="Hi")]),
                ),
            )
        self.assertEqual(generate.await_count, 2)

    def test_malformed_response_without_text(self) -> None:
        generate = AsyncMock(return_value=SimpleNamespace(text="", candidates=[]))
        gemini = GeminiLLMClient(settings=_settings(), client=self._mock_client(generate))

        with self.assertRaises(LLMInvalidResponseError):
            asyncio.run(
                gemini.acomplete(
                    LLMRequest(messages=[LLMMessage(role="user", content="Hi")]),
                ),
            )

    @patch("apps.ai_assistant.llm.gemini_client.genai.Client")
    def test_sdk_client_created_with_api_key(self, client_cls: MagicMock) -> None:
        GeminiLLMClient(settings=_settings())
        client_cls.assert_called_once()
        kwargs = client_cls.call_args.kwargs
        self.assertEqual(kwargs.get("api_key"), "test-key")