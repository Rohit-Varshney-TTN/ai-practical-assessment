"""Pytest fixtures shared across AI assistant tests."""

from __future__ import annotations

import tempfile
from pathlib import Path
from uuid import uuid4

import chromadb
import pytest
from asgiref.sync import async_to_sync

from apps.ai_assistant.config import AssistantSettings, reset_assistant_settings_cache
from apps.ai_assistant.rag.embedding import DeterministicEmbeddingService
from apps.ai_assistant.rag.pipeline import KnowledgeIngestionService
from apps.ai_assistant.rag.vector_store import ChromaVectorStore


@pytest.fixture(autouse=True)
def assistant_test_env(monkeypatch: pytest.MonkeyPatch, tmp_path_factory, request) -> None:
    """
    Enable assistant with stub LLM and a writable ephemeral vector DB path.

    Skipped for unit tests that assert default disabled configuration.
    """
    node_path = str(getattr(request.node, "fspath", ""))
    if "test_config.py" in node_path:
        yield
        reset_assistant_settings_cache()
        return

    chroma_dir = tmp_path_factory.mktemp("assistant_chroma")
    monkeypatch.setenv("ASSISTANT_ENABLED", "1")
    monkeypatch.setenv("ASSISTANT_LLM_PROVIDER", "stub")
    monkeypatch.setenv("ASSISTANT_API_THROTTLE_RATE", "1000/minute")
    monkeypatch.setenv("ASSISTANT_VECTOR_DB_PATH", str(chroma_dir))
    reset_assistant_settings_cache()
    yield
    reset_assistant_settings_cache()


@pytest.fixture
def assessment_kb():
    """Temporary knowledge base with synthetic assessment Markdown."""
    with tempfile.TemporaryDirectory() as tmp:
        kb = Path(tmp) / "kb"
        vector = Path(tmp) / "chroma"
        kb.mkdir()
        (kb / "02_priority_and_sla.md").write_text(
            "# Priority and SLA\n\n"
            "P1 Critical: 30 minute initial response when all users are affected.\n"
            "P2 High: 2 business hours.\n"
            "Consider impact and affected users when choosing priority.\n",
            encoding="utf-8",
        )
        (kb / "07_faq.md").write_text(
            "# FAQ\n\nUse the ticket system for live status. Policies are illustrative.\n",
            encoding="utf-8",
        )
        settings = AssistantSettings.model_construct(
            enabled=True,
            llm_provider="stub",
            knowledge_base_dir=kb,
            vector_db_path=vector,
            vector_db_collection=f"assess_{uuid4().hex[:8]}",
            knowledge_base_version="assessment-v1",
            rag_top_k=5,
            rag_max_distance=1.0,
        )
        client = chromadb.EphemeralClient()
        embeddings = DeterministicEmbeddingService()
        store = ChromaVectorStore(settings=settings, client=client)
        yield settings, store, embeddings
        reset_assistant_settings_cache()


def ingest_assessment_kb(settings, store, embeddings) -> None:
    async def run() -> None:
        await KnowledgeIngestionService(
            settings=settings,
            vector_store=store,
            embedding_service=embeddings,
        ).ingest_all()

    async_to_sync(run)()