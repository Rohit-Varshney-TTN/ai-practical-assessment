"""Retrieve relevant knowledge-base chunks for a user question."""

from __future__ import annotations

import logging

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.llm.validation import validate_user_query
from apps.ai_assistant.rag.embedding import EmbeddingService, get_embedding_service
from apps.ai_assistant.rag.schemas import RetrievedChunk
from apps.ai_assistant.rag.vector_store import VectorStore, get_vector_store

logger = logging.getLogger("apps.ai_assistant.rag.retrieval")


class RetrievalService:
    """Embed questions and perform similarity search with relevance filtering."""

    def __init__(
        self,
        *,
        settings: AssistantSettings | None = None,
        vector_store: VectorStore | None = None,
        embedding_service: EmbeddingService | None = None,
    ) -> None:
        self._settings = settings or get_assistant_settings()
        self._vector_store = vector_store or get_vector_store(self._settings)
        self._embedding_service = embedding_service or get_embedding_service(self._settings)

    async def retrieve(self, question: str) -> list[RetrievedChunk]:
        normalized = validate_user_query(question)
        if self._vector_store.count() == 0:
            logger.info("rag_retrieval_empty_index")
            return []

        query_embedding = await self._embedding_service.embed_query(normalized)
        chunks = self._vector_store.query(
            query_embedding=query_embedding,
            top_k=self._settings.rag_top_k,
            max_distance=self._settings.rag_max_distance,
        )
        logger.info(
            "rag_retrieval_completed hits=%s top_k=%s",
            len(chunks),
            self._settings.rag_top_k,
        )
        return chunks


def get_retrieval_service(
    *,
    settings: AssistantSettings | None = None,
    vector_store: VectorStore | None = None,
    embedding_service: EmbeddingService | None = None,
) -> RetrievalService:
    return RetrievalService(
        settings=settings,
        vector_store=vector_store,
        embedding_service=embedding_service,
    )