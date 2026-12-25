"""Stub LLM client tests."""

from __future__ import annotations

import asyncio
import unittest

from pydantic import SecretStr

from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.llm.base import LLMMessage, LLMRequest
from apps.ai_assistant.llm.factory import get_llm_client


class StubLLMClientTests(unittest.TestCase):
    def test_stub_llm_returns_async_response(self) -> None:
        settings = AssistantSettings.model_construct(
            enabled=True,
            llm_provider="stub",
            llm_api_key=SecretStr("test-key"),
            llm_model="test-model",
        )
        client = get_llm_client(settings)

        async def _run() -> str:
            response = await client.acomplete(
                LLMRequest(messages=[LLMMessage(role="user", content="Hello")]),
            )
            return response.content

        content = asyncio.run(_run())
        self.assertIn("Hello", content)
        self.assertIn("stub", content.lower())

    def test_stub_llm_allowed_when_assistant_disabled(self) -> None:
        settings = AssistantSettings.model_construct(
            enabled=False,
            llm_provider="stub",
            llm_model="test-model",
        )
        client = get_llm_client(settings)
        self.assertEqual(client.__class__.__name__, "StubLLMClient")