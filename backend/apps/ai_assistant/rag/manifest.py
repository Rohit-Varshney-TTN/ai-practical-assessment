"""Persistent ingestion manifest for incremental re-ingestion."""

from __future__ import annotations

import json
import logging
from pathlib import Path
from typing import Any

from pydantic import BaseModel, Field

logger = logging.getLogger("apps.ai_assistant.rag.manifest")


class DocumentManifestEntry(BaseModel):
    content_hash: str
    chunk_ids: list[str] = Field(default_factory=list)


class IngestionManifest(BaseModel):
    documents: dict[str, DocumentManifestEntry] = Field(default_factory=dict)

    @classmethod
    def load(cls, path: Path) -> IngestionManifest:
        if not path.is_file():
            return cls()
        try:
            raw = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            logger.warning("rag_manifest_load_failed path=%s", path.name)
            return cls()
        documents = {
            key: DocumentManifestEntry.model_validate(value)
            for key, value in (raw.get("documents") or {}).items()
        }
        return cls(documents=documents)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        payload: dict[str, Any] = {
            "documents": {key: entry.model_dump() for key, entry in self.documents.items()},
        }
        path.write_text(json.dumps(payload, indent=2), encoding="utf-8")

    def get(self, source: str) -> DocumentManifestEntry | None:
        return self.documents.get(source)

    def upsert(self, source: str, *, content_hash: str, chunk_ids: list[str]) -> None:
        self.documents[source] = DocumentManifestEntry(
            content_hash=content_hash,
            chunk_ids=chunk_ids,
        )

    def remove(self, source: str) -> list[str]:
        entry = self.documents.pop(source, None)
        return list(entry.chunk_ids) if entry else []