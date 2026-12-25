"""Discover and load static Markdown knowledge-base documents."""

from __future__ import annotations

import hashlib
import logging
import re
from pathlib import Path

from apps.ai_assistant.exceptions import RAGIngestionError
from apps.ai_assistant.rag.schemas import DocumentMetadata

logger = logging.getLogger("apps.ai_assistant.rag.ingestion")

SKIP_FILENAMES = frozenset({"readme.md"})
DOCUMENT_TYPE_RULES: tuple[tuple[re.Pattern[str], str], ...] = (
    (re.compile(r"faq", re.I), "faq"),
    (re.compile(r"boundaries|roles|access|priority|sla|lifecycle", re.I), "policy"),
    (re.compile(r"product", re.I), "product"),
    (re.compile(r"troubleshoot", re.I), "troubleshooting"),
    (re.compile(r"evaluation", re.I), "evaluation"),
)


def discover_markdown_files(root: Path) -> list[Path]:
    """Recursively discover ingestible Markdown files."""
    if not root.is_dir():
        raise RAGIngestionError(f"Knowledge base directory does not exist: {root}")
    resolved_root = root.resolve()
    files: list[Path] = []
    for path in sorted(root.rglob("*.md")):
        if not path.is_file() or path.name.lower() in SKIP_FILENAMES:
            continue
        if not path.resolve().is_relative_to(resolved_root):
            logger.warning("rag_skip_outside_kb path=%s", path)
            continue
        files.append(path)
    return files


def load_document(path: Path, *, knowledge_base_root: Path, kb_version: str) -> DocumentMetadata | None:
    """
    Load document text and metadata.

    Returns ``None`` for empty or invalid documents (logged, non-fatal).
    """
    try:
        content = path.read_text(encoding="utf-8")
    except OSError as exc:
        logger.warning("rag_document_read_failed source=%s", _relative_source(path, knowledge_base_root))
        return None

    normalized = content.strip()
    if not normalized:
        logger.info("rag_document_skipped_empty source=%s", _relative_source(path, knowledge_base_root))
        return None

    content_hash = hashlib.sha256(normalized.encode("utf-8")).hexdigest()
    source = _relative_source(path, knowledge_base_root)
    title = _extract_title(normalized) or path.stem.replace("_", " ").title()

    return DocumentMetadata(
        source=source,
        document_type=_infer_document_type(path.name),
        version=kb_version,
        synthetic=True,
        content_hash=content_hash,
        title=title,
    )


def read_document_content(path: Path) -> str:
    """Read normalized Markdown text or raise when unreadable."""
    try:
        return path.read_text(encoding="utf-8").strip()
    except OSError as exc:
        raise RAGIngestionError(f"Unable to read document: {path}") from exc


def _relative_source(path: Path, root: Path) -> str:
    try:
        return path.resolve().relative_to(root.resolve()).as_posix()
    except ValueError:
        return path.name


def _extract_title(content: str) -> str:
    for line in content.splitlines():
        match = re.match(r"^#\s+(.+)$", line.strip())
        if match:
            return match.group(1).strip()
    return ""


def _infer_document_type(filename: str) -> str:
    for pattern, doc_type in DOCUMENT_TYPE_RULES:
        if pattern.search(filename):
            return doc_type
    return "guide"