"""RAG ingestion, retrieval, and vector storage."""

from apps.ai_assistant.rag.pipeline import ingest_knowledge_base
from apps.ai_assistant.rag.retrieval import RetrievalService, get_retrieval_service
from apps.ai_assistant.rag.schemas import GroundedAnswer, IngestionStats, RetrievedChunk

__all__ = [
    "GroundedAnswer",
    "IngestionStats",
    "RetrievedChunk",
    "RetrievalService",
    "get_retrieval_service",
    "ingest_knowledge_base",
]