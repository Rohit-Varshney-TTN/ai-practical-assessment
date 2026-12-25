"""Unit tests for the reusable LLM service."""

from __future__ import annotations

import asyncio
import unittest
from unittest.mock import AsyncMock

from pydantic import SecretStr

from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.exceptions import (
    LLMInvalidRequestError,
    LLMInvalidResponseError,
    LLMRateLimitError,
    LLMRequestTimeoutError,
    LLMUnavailableError,
)
from apps.ai_assistant.llm.base import LLMMessage, LLMRequest, LLMResponse
from apps.ai_assistant.llm.service import LLMService


class FakeLLMClient:
    def __init__(self, handler) -> None:
        self._handler = handler
        self.calls = 0

    async def acomplete(self, request: LLMRequest) -> LLMResponse:
        self.calls += 1
        return await self._handler(request)


class LLMServiceTests(unittest.TestCase):
    def _settings(self) -> AssistantSettings:
        return AssistantSettings.model_construct(
            enabled=True,
            llm_provider="stub",
            llm_api_key=SecretStr("test-key"),
            llm_model="test-model",
        )

    def test_successful_llm_response(self) -> None:
        async def handler(request: LLMRequest) -> LLMResponse:
            self.assertTrue(any(message.role == "system" for message in request.messages))
            self.assertEqual(request.messages[-1].content, "How do I triage tickets?")
            return LLMResponse(content="Use the triage checklist.", model="test-model")

        service = LLMService(
            settings=self._settings(),
            client=FakeLLMClient(handler),
        )
        response = asyncio.run(
            service.complete_user_query(user_query="How do I triage tickets?"),
        )
        self.assertEqual(response.content, "Use the triage checklist.")

    def test_empty_query_raises(self) -> None:
        service = LLMService(
            settings=self._settings(),
            client=FakeLLMClient(AsyncMock()),
        )
        with self.assertRaises(LLMInvalidRequestError):
            asyncio.run(service.complete_user_query(user_query="   "))

    def test_invalid_api_key_surface_as_unavailable(self) -> None:
        async def handler(_request: LLMRequest) -> LLMResponse:
            raise LLMUnavailableError("LLM authentication failed.")

        service = LLMService(settings=self._settings(), client=FakeLLMClient(handler))
        with self.assertRaises(LLMUnavailableError) as ctx:
            asyncio.run(service.complete_user_query(user_query="Hello"))
        self.assertNotIn("API key", ctx.exception.user_message)

    def test_timeout(self) -> None:
        async def handler(_request: LLMRequest) -> LLMResponse:
            raise LLMRequestTimeoutError("LLM request timed out.")

        service = LLMService(settings=self._settings(), client=FakeLLMClient(handler))
        with self.assertRaises(LLMRequestTimeoutError):
            asyncio.run(service.complete_user_query(user_query="Hello"))

    def test_rate_limit(self) -> None:
        async def handler(_request: LLMRequest) -> LLMResponse:
            raise LLMRateLimitError("LLM rate limit exceeded.")

        service = LLMService(settings=self._settings(), client=FakeLLMClient(handler))
        with self.assertRaises(LLMRateLimitError):
            asyncio.run(service.complete_user_query(user_query="Hello"))

    def test_malformed_empty_response(self) -> None:
        async def handler(_request: LLMRequest) -> LLMResponse:
            return LLMResponse(content="  ", model="test-model")

        service = LLMService(settings=self._settings(), client=FakeLLMClient(handler))
        with self.assertRaises(LLMInvalidResponseError):
            asyncio.run(service.complete_user_query(user_query="Hello"))

    def test_llm_service_unavailable(self) -> None:
        async def handler(_request: LLMRequest) -> LLMResponse:
            raise LLMUnavailableError("LLM request failed.")

        service = LLMService(settings=self._settings(), client=FakeLLMClient(handler))
        with self.assertRaises(LLMUnavailableError):
            asyncio.run(service.complete_user_query(user_query="Hello"))

    def test_structured_conversation_messages(self) -> None:
        async def handler(request: LLMRequest) -> LLMResponse:
            roles = [message.role for message in request.messages]
            self.assertEqual(roles[-1], "user")
            return LLMResponse(content="Acknowledged.", model="test-model")

        service = LLMService(
            settings=self._settings(),
            client=FakeLLMClient(handler),
        )
        response = asyncio.run(
            service.complete_user_query(
                user_query="Next step?",
                conversation=[
                    LLMMessage(role="user", content="Prior question"),
                    LLMMessage(role="assistant", content="Prior answer"),
                ],
            ),
        )
        self.assertEqual(response.content, "Acknowledged.")