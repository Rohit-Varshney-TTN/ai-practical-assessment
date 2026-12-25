"""End-to-end knowledge-base ingestion pipeline."""

from __future__ import annotations

import logging
from pathlib import Path

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.rag.chunking import ChunkingConfig, chunk_document
from apps.ai_assistant.rag.embedding import EmbeddingService, get_embedding_service
from apps.ai_assistant.rag.ingestion import discover_markdown_files, load_document, read_document_content
from apps.ai_assistant.rag.manifest import IngestionManifest
from apps.ai_assistant.rag.schemas import IngestionStats, TextChunk
from apps.ai_assistant.rag.vector_store import VectorStore, get_vector_store

logger = logging.getLogger("apps.ai_assistant.rag.pipeline")


class KnowledgeIngestionService:
    """Ingest static Markdown into the vector store with incremental updates."""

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
        self._manifest_path = self._settings.vector_db_resolved() / "ingestion_manifest.json"

    @property
    def manifest_path(self) -> Path:
        return self._manifest_path

    async def ingest_all(self) -> IngestionStats:
        stats = IngestionStats()
        kb_root = self._settings.knowledge_base_resolved()
        manifest = IngestionManifest.load(self._manifest_path)
        chunking = ChunkingConfig(
            max_chunk_chars=self._settings.rag_chunk_size,
            overlap_chars=self._settings.rag_chunk_overlap,
            min_chunk_chars=self._settings.rag_min_chunk_size,
        )

        files = discover_markdown_files(kb_root)
        stats.documents_discovered = len(files)
        seen_sources: set[str] = set()

        for path in files:
            metadata = load_document(
                path,
                knowledge_base_root=kb_root,
                kb_version=self._settings.knowledge_base_version,
            )
            if metadata is None:
                stats.documents_skipped_invalid += 1
                continue

            seen_sources.add(metadata.source)
            existing = manifest.get(metadata.source)
            if existing and existing.content_hash == metadata.content_hash:
                stats.documents_skipped_unchanged += 1
                continue

            content = read_document_content(path)
            chunks = chunk_document(content=content, metadata=metadata, config=chunking)
            if not chunks:
                stats.documents_skipped_invalid += 1
                continue

            if existing:
                deleted = self._vector_store.delete_chunks(existing.chunk_ids)
                stats.chunks_deleted += deleted

            embeddings = await self._embedding_service.embed_documents([c.text for c in chunks])
            self._vector_store.upsert_chunks(chunks, embeddings)
            manifest.upsert(
                metadata.source,
                content_hash=metadata.content_hash,
                chunk_ids=[chunk.chunk_id for chunk in chunks],
            )
            stats.documents_ingested += 1
            stats.chunks_written += len(chunks)
            logger.info(
                "rag_document_ingested source=%s chunks=%s",
                metadata.source,
                len(chunks),
            )

        removed_sources = set(manifest.documents) - seen_sources
        for source in removed_sources:
            chunk_ids = manifest.remove(source)
            stats.chunks_deleted += self._vector_store.delete_chunks(chunk_ids)

        manifest.save(self._manifest_path)
        return stats


async def ingest_knowledge_base(
    *,
    settings: AssistantSettings | None = None,
    vector_store: VectorStore | None = None,
    embedding_service: EmbeddingService | None = None,
) -> IngestionStats:
    service = KnowledgeIngestionService(
        settings=settings,
        vector_store=vector_store,
        embedding_service=embedding_service,
    )
    return await service.ingest_all()