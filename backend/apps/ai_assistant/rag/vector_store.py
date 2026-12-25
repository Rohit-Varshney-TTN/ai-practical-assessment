"""Chroma vector store for knowledge-base chunks."""

from __future__ import annotations

import logging
from typing import Any, Protocol, runtime_checkable

import chromadb
from chromadb.api.models.Collection import Collection

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.exceptions import RAGVectorStoreError
from apps.ai_assistant.rag.schemas import RetrievedChunk, TextChunk

logger = logging.getLogger("apps.ai_assistant.rag.vector")


@runtime_checkable
class VectorStore(Protocol):
    def upsert_chunks(self, chunks: list[TextChunk], embeddings: list[list[float]]) -> None: ...
    def delete_chunks(self, chunk_ids: list[str]) -> int: ...
    def count(self) -> int: ...
    def query(
        self,
        *,
        query_embedding: list[float],
        top_k: int,
        max_distance: float,
    ) -> list[RetrievedChunk]: ...


class ChromaVectorStore:
    """Persistent Chroma collection for support KB chunks."""

    def __init__(
        self,
        *,
        settings: AssistantSettings,
        client: chromadb.ClientAPI | None = None,
    ) -> None:
        self._settings = settings
        persist_path = str(settings.vector_db_resolved())
        try:
            self._client = client or chromadb.PersistentClient(path=persist_path)
            self._collection: Collection = self._client.get_or_create_collection(
                name=settings.vector_db_collection,
                metadata={"hnsw:space": "cosine"},
            )
        except Exception as exc:
            raise RAGVectorStoreError("Unable to initialize vector store.") from exc

    def upsert_chunks(self, chunks: list[TextChunk], embeddings: list[list[float]]) -> None:
        if len(chunks) != len(embeddings):
            raise RAGVectorStoreError("Chunk and embedding counts must match.")
        if not chunks:
            return
        try:
            self._collection.upsert(
                ids=[chunk.chunk_id for chunk in chunks],
                documents=[chunk.text for chunk in chunks],
                embeddings=embeddings,
                metadatas=[_chunk_metadata(chunk) for chunk in chunks],
            )
        except Exception as exc:
            raise RAGVectorStoreError("Unable to store knowledge chunks.") from exc

    def delete_chunks(self, chunk_ids: list[str]) -> int:
        if not chunk_ids:
            return 0
        try:
            self._collection.delete(ids=chunk_ids)
        except Exception as exc:
            raise RAGVectorStoreError("Unable to delete knowledge chunks.") from exc
        return len(chunk_ids)

    def count(self) -> int:
        try:
            return int(self._collection.count())
        except Exception as exc:
            raise RAGVectorStoreError("Unable to read vector store size.") from exc

    def query(
        self,
        *,
        query_embedding: list[float],
        top_k: int,
        max_distance: float,
    ) -> list[RetrievedChunk]:
        try:
            result = self._collection.query(
                query_embeddings=[query_embedding],
                n_results=max(top_k, 1),
                include=["documents", "metadatas", "distances"],
            )
        except Exception as exc:
            raise RAGVectorStoreError("Knowledge search failed.") from exc

        return _parse_query_result(result, max_distance=max_distance)


def _chunk_metadata(chunk: TextChunk) -> dict[str, str | int | float | bool]:
    return {
        "source": chunk.metadata.source,
        "section": chunk.section,
        "document_type": chunk.metadata.document_type,
        "version": chunk.metadata.version,
        "synthetic": chunk.metadata.synthetic,
        "content_hash": chunk.metadata.content_hash,
        "chunk_index": chunk.chunk_index,
        "title": chunk.metadata.title,
    }


def _parse_query_result(result: dict[str, Any], *, max_distance: float) -> list[RetrievedChunk]:
    ids = (result.get("ids") or [[]])[0]
    documents = (result.get("documents") or [[]])[0]
    metadatas = (result.get("metadatas") or [[]])[0]
    distances = (result.get("distances") or [[]])[0]

    retrieved: list[RetrievedChunk] = []
    for chunk_id, document, metadata, distance in zip(ids, documents, metadatas, distances, strict=False):
        if distance is None or distance > max_distance:
            continue
        meta = metadata or {}
        retrieved.append(
            RetrievedChunk(
                chunk_id=chunk_id,
                text=document or "",
                source=str(meta.get("source", "")),
                section=str(meta.get("section", "")),
                document_type=str(meta.get("document_type", "")),
                distance=float(distance),
            ),
        )
    return [item for item in retrieved if item.text.strip()]


def get_vector_store(
    settings: AssistantSettings | None = None,
    *,
    client: chromadb.ClientAPI | None = None,
) -> VectorStore:
    return ChromaVectorStore(settings=settings or get_assistant_settings(), client=client)