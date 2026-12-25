"""Markdown-aware document chunking."""

from __future__ import annotations

import hashlib
import re
from dataclasses import dataclass

from apps.ai_assistant.rag.schemas import DocumentMetadata, TextChunk

HEADER_RE = re.compile(r"^(#{1,6})\s+(.+)$")


@dataclass(frozen=True, slots=True)
class ChunkingConfig:
    max_chunk_chars: int
    overlap_chars: int
    min_chunk_chars: int


def chunk_document(
    *,
    content: str,
    metadata: DocumentMetadata,
    config: ChunkingConfig,
) -> list[TextChunk]:
    """Split a Markdown document by headings, then by size with overlap."""
    sections = _split_by_headings(content)
    chunks: list[TextChunk] = []
    chunk_index = 0

    for section_title, section_body in sections:
        section_text = _format_section(section_title, section_body)
        if len(section_text) <= config.max_chunk_chars:
            if len(section_text.strip()) >= config.min_chunk_chars:
                chunks.append(_make_chunk(metadata, section_text, section_title, chunk_index))
                chunk_index += 1
            continue

        for piece in _split_with_overlap(
            section_text,
            max_chars=config.max_chunk_chars,
            overlap=config.overlap_chars,
            min_chars=config.min_chunk_chars,
        ):
            chunks.append(_make_chunk(metadata, piece, section_title, chunk_index))
            chunk_index += 1

    return chunks


def _split_by_headings(content: str) -> list[tuple[str, str]]:
    lines = content.splitlines()
    sections: list[tuple[str, str]] = []
    current_title = "Document"
    current_lines: list[str] = []

    for line in lines:
        match = HEADER_RE.match(line.strip())
        if match:
            if current_lines:
                sections.append((current_title, "\n".join(current_lines).strip()))
            current_title = match.group(2).strip()
            current_lines = []
        else:
            current_lines.append(line)

    if current_lines:
        sections.append((current_title, "\n".join(current_lines).strip()))
    return sections


def _format_section(title: str, body: str) -> str:
    body = body.strip()
    if not body:
        return f"# {title}".strip()
    return f"# {title}\n\n{body}".strip()


def _split_with_overlap(
    text: str,
    *,
    max_chars: int,
    overlap: int,
    min_chars: int,
) -> list[str]:
    if len(text) <= max_chars:
        return [text] if len(text.strip()) >= min_chars else []

    pieces: list[str] = []
    start = 0
    while start < len(text):
        end = min(start + max_chars, len(text))
        piece = text[start:end].strip()
        if len(piece) >= min_chars:
            pieces.append(piece)
        if end >= len(text):
            break
        start = max(end - overlap, start + 1)
    return pieces


def _make_chunk(
    metadata: DocumentMetadata,
    text: str,
    section: str,
    chunk_index: int,
) -> TextChunk:
    stable = f"{metadata.content_hash}:{chunk_index}:{section}"
    chunk_id = hashlib.sha256(stable.encode()).hexdigest()[:32]
    return TextChunk(
        chunk_id=chunk_id,
        text=text,
        metadata=metadata,
        section=section,
        chunk_index=chunk_index,
    )