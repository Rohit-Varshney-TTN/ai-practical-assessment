"""Pydantic models for RAG ingestion, retrieval, and answers."""

from __future__ import annotations

from pydantic import BaseModel, Field


class DocumentMetadata(BaseModel):
    source: str = Field(description="Repository-relative path to the Markdown file.")
    document_type: str
    version: str
    synthetic: bool = True
    content_hash: str
    title: str = ""


class TextChunk(BaseModel):
    chunk_id: str
    text: str
    metadata: DocumentMetadata
    section: str = ""
    chunk_index: int = 0


class IngestionStats(BaseModel):
    documents_discovered: int = 0
    documents_ingested: int = 0
    documents_skipped_unchanged: int = 0
    documents_skipped_invalid: int = 0
    chunks_written: int = 0
    chunks_deleted: int = 0


class RetrievedChunk(BaseModel):
    chunk_id: str
    text: str
    source: str
    section: str
    document_type: str
    distance: float


class Citation(BaseModel):
    source: str
    section: str


class GroundedAnswer(BaseModel):
    answer: str
    citations: list[Citation]
    grounded: bool
    abstained: bool = False