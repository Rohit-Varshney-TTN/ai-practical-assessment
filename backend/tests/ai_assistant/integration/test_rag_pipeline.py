"""Integration tests for RAG ingestion and retrieval."""

from __future__ import annotations

import asyncio
import tempfile
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, MagicMock

import chromadb

from apps.ai_assistant.config import AssistantSettings
from apps.ai_assistant.exceptions import RAGEmbeddingError, RAGVectorStoreError
from apps.ai_assistant.llm.base import LLMResponse
from apps.ai_assistant.rag.embedding import DeterministicEmbeddingService
from apps.ai_assistant.rag.pipeline import KnowledgeIngestionService
from apps.ai_assistant.rag.retrieval import RetrievalService
from apps.ai_assistant.rag.vector_store import ChromaVectorStore
from apps.ai_assistant.services.grounded_answer import GroundedAnswerService


class TrackingEmbeddingService(DeterministicEmbeddingService):
    def __init__(self) -> None:
        super().__init__()
        self.document_batches = 0

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        self.document_batches += 1
        return await super().embed_documents(texts)


class RagPipelineIntegrationTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        self.root = Path(self._tmp.name)
        self.kb = self.root / "kb"
        self.vector = self.root / "chroma"
        self.kb.mkdir()
        self._write_doc(
            "02_priority_and_sla.md",
            "# Priority and SLA\n\nP1 Critical response target is 30 minutes.\n",
        )
        self._write_doc("07_faq.md", "# FAQ\n\nUse tools for live ticket status.\n")
        self.settings = AssistantSettings.model_construct(
            enabled=True,
            llm_provider="stub",
            knowledge_base_dir=self.kb,
            vector_db_path=self.vector,
            vector_db_collection="test_kb",
            knowledge_base_version="test-v1",
            rag_top_k=3,
            rag_max_distance=1.0,
        )
        self.client = chromadb.EphemeralClient()
        self.embeddings = TrackingEmbeddingService()
        self.store = ChromaVectorStore(settings=self.settings, client=self.client)

    def tearDown(self) -> None:
        self._tmp.cleanup()

    def _write_doc(self, name: str, content: str) -> None:
        (self.kb / name).write_text(content, encoding="utf-8")

    def test_successful_ingestion_and_relevant_retrieval(self) -> None:
        async def run() -> None:
            ingestion = KnowledgeIngestionService(
                settings=self.settings,
                vector_store=self.store,
                embedding_service=self.embeddings,
            )
            stats = await ingestion.ingest_all()
            self.assertEqual(stats.documents_ingested, 2)
            self.assertGreater(stats.chunks_written, 0)

            retrieval = RetrievalService(
                settings=self.settings,
                vector_store=self.store,
                embedding_service=self.embeddings,
            )
            hits = await retrieval.retrieve("What is the P1 response target?")
            self.assertTrue(any("30 minutes" in hit.text for hit in hits))

        asyncio.run(run())

    def test_duplicate_document_ingestion_skips_reembedding(self) -> None:
        async def run() -> None:
            ingestion = KnowledgeIngestionService(
                settings=self.settings,
                vector_store=self.store,
                embedding_service=self.embeddings,
            )
            await ingestion.ingest_all()
            first_batches = self.embeddings.document_batches
            stats = await ingestion.ingest_all()
            self.assertEqual(stats.documents_skipped_unchanged, 2)
            self.assertEqual(self.embeddings.document_batches, first_batches)

        asyncio.run(run())

    def test_changed_document_reingestion(self) -> None:
        async def run() -> None:
            ingestion = KnowledgeIngestionService(
                settings=self.settings,
                vector_store=self.store,
                embedding_service=self.embeddings,
            )
            await ingestion.ingest_all()
            self._write_doc(
                "02_priority_and_sla.md",
                "# Priority and SLA\n\nP1 Critical response target is 45 minutes.\n",
            )
            stats = await ingestion.ingest_all()
            self.assertEqual(stats.documents_ingested, 1)
            hits = await RetrievalService(
                settings=self.settings,
                vector_store=self.store,
                embedding_service=self.embeddings,
            ).retrieve("P1 response target")
            self.assertTrue(any("45 minutes" in hit.text for hit in hits))

        asyncio.run(run())

    def test_irrelevant_retrieval_filtered_by_distance(self) -> None:
        tight_settings = AssistantSettings.model_construct(
            enabled=True,
            llm_provider="stub",
            knowledge_base_dir=self.kb,
            vector_db_path=self.vector,
            vector_db_collection="test_kb_tight",
            knowledge_base_version="test-v1",
            rag_top_k=3,
            rag_max_distance=0.05,
        )
        tight_store = ChromaVectorStore(settings=tight_settings, client=chromadb.EphemeralClient())
        async def run() -> None:
            await KnowledgeIngestionService(
                settings=tight_settings,
                vector_store=tight_store,
                embedding_service=self.embeddings,
            ).ingest_all()
            hits = await RetrievalService(
                settings=tight_settings,
                vector_store=tight_store,
                embedding_service=self.embeddings,
            ).retrieve("refund policy for international retail partners")
            self.assertEqual(hits, [])

        asyncio.run(run())

    def test_empty_knowledge_base_abstains_without_llm(self) -> None:
        class EmptyVectorStore:
            def count(self) -> int:
                return 0

            def upsert_chunks(self, chunks, embeddings) -> None:  # noqa: ANN001
                raise AssertionError("not expected")

            def delete_chunks(self, chunk_ids):  # noqa: ANN001
                return 0

            def query(self, *, query_embedding, top_k, max_distance):  # noqa: ANN001
                raise AssertionError("query should not run on empty index")

        llm = AsyncMock()
        service = GroundedAnswerService(
            settings=self.settings,
            retrieval=RetrievalService(
                settings=self.settings,
                vector_store=EmptyVectorStore(),  # type: ignore[arg-type]
                embedding_service=self.embeddings,
            ),
            llm=llm,  # type: ignore[arg-type]
        )

        async def run() -> None:
            result = await service.answer_knowledge_question("What is P1 SLA?")
            self.assertTrue(result.abstained)
            self.assertFalse(result.grounded)
            llm.complete_user_query.assert_not_called()

        asyncio.run(run())

    def test_unsupported_question_abstains(self) -> None:
        mock_llm = MagicMock()
        mock_llm.complete_user_query = AsyncMock(
            return_value=LLMResponse(
                content="I could not find enough information in the knowledge base to answer that question.",
                model="stub",
            ),
        )

        async def run() -> None:
            await KnowledgeIngestionService(
                settings=self.settings,
                vector_store=self.store,
                embedding_service=self.embeddings,
            ).ingest_all()
            service = GroundedAnswerService(
                settings=self.settings,
                retrieval=RetrievalService(
                    settings=self.settings,
                    vector_store=self.store,
                    embedding_service=self.embeddings,
                ),
                llm=mock_llm,  # type: ignore[arg-type]
            )
            answer = await service.answer_knowledge_question("What is the refund policy for a real retailer?")
            self.assertTrue(answer.abstained or "could not find enough information" in answer.answer.lower())

        asyncio.run(run())

    def test_embedding_service_failure(self) -> None:
        class FailingEmbedding(DeterministicEmbeddingService):
            async def embed_query(self, text: str) -> list[float]:
                raise RAGEmbeddingError("Embedding down.")

        async def run() -> None:
            await KnowledgeIngestionService(
                settings=self.settings,
                vector_store=self.store,
                embedding_service=self.embeddings,
            ).ingest_all()
            with self.assertRaises(RAGEmbeddingError):
                await RetrievalService(
                    settings=self.settings,
                    vector_store=self.store,
                    embedding_service=FailingEmbedding(),
                ).retrieve("P1 response target")

        asyncio.run(run())

    def test_vector_database_unavailable(self) -> None:
        broken = ChromaVectorStore(settings=self.settings, client=self.client)
        broken._collection = None  # type: ignore[assignment]
        with self.assertRaises(RAGVectorStoreError):
            broken.count()