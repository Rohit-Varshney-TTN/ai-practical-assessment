"""Health status unit tests."""

from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.services.health import build_health_status


class AssistantHealthTests(unittest.TestCase):
    def test_build_health_status_reflects_paths(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            kb = root / "kb"
            kb.mkdir()
            vector_root = root / "vectors"
            vector_root.mkdir()
            settings = AssistantSettings.model_construct(
                enabled=False,
                knowledge_base_dir=kb,
                vector_db_path=vector_root / "chroma",
            )
            status = build_health_status(settings)
            self.assertFalse(status.enabled)
            self.assertTrue(status.knowledge_base_configured)
            self.assertTrue(status.vector_db_path_configured)
            self.assertEqual(status.llm_provider, "gemini")