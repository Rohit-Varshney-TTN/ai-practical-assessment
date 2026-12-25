"""Embedding generation for RAG (Gemini via google-genai)."""

from __future__ import annotations

import asyncio
import logging
from typing import Protocol, runtime_checkable

from google import genai
from google.genai import types

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.exceptions import RAGEmbeddingError

logger = logging.getLogger("apps.ai_assistant.rag.embedding")


@runtime_checkable
class EmbeddingService(Protocol):
    async def embed_documents(self, texts: list[str]) -> list[list[float]]: ...
    async def embed_query(self, text: str) -> list[float]: ...


class GeminiEmbeddingService:
    """Generate embeddings with the same model for documents and queries."""

    def __init__(
        self,
        *,
        settings: AssistantSettings,
        client: genai.Client | None = None,
    ) -> None:
        settings.require_llm_credentials()
        api_key = settings.llm_api_key.get_secret_value()  # type: ignore[union-attr]
        self._settings = settings
        self._client = client or genai.Client(api_key=api_key)
        self._model = settings.embedding_model

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        if not texts:
            return []
        return await self._embed_batch(texts, task_type="RETRIEVAL_DOCUMENT")

    async def embed_query(self, text: str) -> list[float]:
        normalized = text.strip()
        if not normalized:
            raise RAGEmbeddingError("Query text is empty.")
        vectors = await self._embed_batch([normalized], task_type="RETRIEVAL_QUERY")
        return vectors[0]

    async def _embed_batch(self, texts: list[str], *, task_type: str) -> list[list[float]]:
        try:
            return await asyncio.wait_for(
                asyncio.to_thread(self._embed_sync, texts, task_type),
                timeout=self._settings.llm_timeout_seconds,
            )
        except RAGEmbeddingError:
            raise
        except Exception as exc:
            logger.warning("rag_embedding_failed model=%s batch_size=%s", self._model, len(texts))
            raise RAGEmbeddingError("Embedding request failed.") from exc

    def _embed_sync(self, texts: list[str], task_type: str) -> list[list[float]]:
        model = self._model
        if not model.startswith("models/"):
            model = f"models/{model}"
        response = self._client.models.embed_content(
            model=model,
            contents=texts,
            config=types.EmbedContentConfig(task_type=task_type),
        )
        embeddings = getattr(response, "embeddings", None) or []
        vectors: list[list[float]] = []
        for item in embeddings:
            values = getattr(item, "values", None)
            if not values:
                raise RAGEmbeddingError("Embedding response missing vector values.")
            vectors.append(list(values))
        if len(vectors) != len(texts):
            raise RAGEmbeddingError("Embedding batch size mismatch.")
        return vectors


class DeterministicEmbeddingService:
    """Offline/test embedding provider with stable pseudo-vectors."""

    def __init__(self, *, dimensions: int = 48) -> None:
        self._dimensions = dimensions

    async def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [self._vector(text) for text in texts]

    async def embed_query(self, text: str) -> list[float]:
        if not text.strip():
            raise RAGEmbeddingError("Query text is empty.")
        return self._vector(text)

    def _vector(self, text: str) -> list[float]:
        import hashlib

        digest = hashlib.sha256(text.encode("utf-8")).digest()
        base = [byte / 255.0 for byte in digest]
        repeated = (base * ((self._dimensions // len(base)) + 1))[: self._dimensions]
        norm = sum(value * value for value in repeated) ** 0.5 or 1.0
        return [value / norm for value in repeated]


def get_embedding_service(
    settings: AssistantSettings | None = None,
    *,
    client: genai.Client | None = None,
    provider: str | None = None,
) -> EmbeddingService:
    resolved = settings or get_assistant_settings()
    selected = (provider or resolved.resolve_embedding_provider()).lower()
    if selected in {"deterministic", "stub"}:
        return DeterministicEmbeddingService()
    if selected in {"gemini", "google"}:
        return GeminiEmbeddingService(settings=resolved, client=client)
    raise RAGEmbeddingError(f"Unsupported embedding provider: {selected}")