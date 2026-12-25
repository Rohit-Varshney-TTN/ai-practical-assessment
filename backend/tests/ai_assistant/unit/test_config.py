"""Unit tests for assistant configuration."""

from __future__ import annotations

import os
import tempfile
import unittest
import unittest.mock
from pathlib import Path

from pydantic import SecretStr

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings, reset_assistant_settings_cache
from apps.ai_assistant.exceptions import AssistantConfigurationError


class AssistantConfigTests(unittest.TestCase):
    def tearDown(self) -> None:
        reset_assistant_settings_cache()

    def test_default_settings_disable_assistant(self) -> None:
        with unittest.mock.patch.dict(
            os.environ,
            {"ASSISTANT_ENABLED": "0"},
            clear=False,
        ):
            reset_assistant_settings_cache()
            settings = AssistantSettings()
        self.assertFalse(settings.enabled)
        self.assertEqual(settings.llm_provider, "gemini")
        self.assertEqual(settings.rag_top_k, 5)

    def test_enabled_requires_api_key(self) -> None:
        settings = AssistantSettings.model_construct(enabled=True, llm_api_key=None)
        with self.assertRaises(AssistantConfigurationError):
            settings.require_llm_credentials()

    def test_secret_api_key_not_exposed_in_repr(self) -> None:
        settings = AssistantSettings(
            enabled=True,
            llm_api_key=SecretStr("super-secret"),
        )
        self.assertNotIn("super-secret", repr(settings))

    def test_knowledge_base_path_expands_user(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            kb = Path(tmp) / "kb"
            kb.mkdir()
            os.environ["ASSISTANT_KNOWLEDGE_BASE_DIR"] = str(kb)
            reset_assistant_settings_cache()
            settings = get_assistant_settings()
            self.assertEqual(settings.knowledge_base_resolved(), kb.resolve())

    def test_get_assistant_settings_is_cached(self) -> None:
        os.environ["ASSISTANT_RAG_TOP_K"] = "7"
        reset_assistant_settings_cache()
        first = get_assistant_settings()
        os.environ["ASSISTANT_RAG_TOP_K"] = "9"
        second = get_assistant_settings()
        self.assertIs(first, second)
        self.assertEqual(first.rag_top_k, 7)