"""Ensure RAG ingestion stays within the static knowledge-base directory."""

from __future__ import annotations

from pathlib import Path

import pytest

from apps.ai_assistant.exceptions import RAGIngestionError
from apps.ai_assistant.rag.ingestion import discover_markdown_files


def test_discover_skips_files_outside_kb_root(tmp_path: Path) -> None:
    kb = tmp_path / "kb"
    kb.mkdir()
    (kb / "policy.md").write_text("# Policy\nAllowed.", encoding="utf-8")

    outside = tmp_path / "outside.md"
    outside.write_text("# Tickets dump\nsecret", encoding="utf-8")

    files = discover_markdown_files(kb)
    sources = {path.name for path in files}
    assert "policy.md" in sources
    assert "outside.md" not in sources


def test_discover_raises_when_kb_missing(tmp_path: Path) -> None:
    with pytest.raises(RAGIngestionError):
        discover_markdown_files(tmp_path / "missing")