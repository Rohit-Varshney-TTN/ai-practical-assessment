"""Markdown chunking tests."""

from __future__ import annotations

import unittest

from apps.ai_assistant.rag.chunking import ChunkingConfig, chunk_document
from apps.ai_assistant.rag.schemas import DocumentMetadata


class RagChunkingTests(unittest.TestCase):
    def _meta(self) -> DocumentMetadata:
        return DocumentMetadata(
            source="02_priority_and_sla.md",
            document_type="policy",
            version="v1",
            content_hash="abc123",
            title="Priority and SLA",
        )

    def test_splits_by_heading_and_preserves_table_context(self) -> None:
        content = (
            "# Priority and SLA\n\n"
            "| Priority | Target |\n"
            "|---|---|\n"
            "| P1 | 30 minutes |\n\n"
            "## Escalation\n"
            "Escalate when impact increases."
        )
        chunks = chunk_document(
            content=content,
            metadata=self._meta(),
            config=ChunkingConfig(max_chunk_chars=1200, overlap_chars=100, min_chunk_chars=20),
        )
        self.assertGreaterEqual(len(chunks), 2)
        sla_chunk = next(chunk for chunk in chunks if "P1" in chunk.text)
        self.assertIn("| P1 | 30 minutes |", sla_chunk.text)
        self.assertEqual(sla_chunk.section, "Priority and SLA")

    def test_splits_large_sections_with_overlap(self) -> None:
        body = "Sentence. " * 400
        content = f"# Section\n\n{body}"
        chunks = chunk_document(
            content=content,
            metadata=self._meta(),
            config=ChunkingConfig(max_chunk_chars=500, overlap_chars=50, min_chunk_chars=40),
        )
        self.assertGreater(len(chunks), 1)