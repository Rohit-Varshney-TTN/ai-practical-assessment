"""Supported LLM provider identifiers."""

from __future__ import annotations

from typing import Final

PROVIDER_GEMINI: Final = "gemini"
PROVIDER_GOOGLE: Final = "google"
PROVIDER_STUB: Final = "stub"

SUPPORTED_LLM_PROVIDERS: frozenset[str] = frozenset(
    {PROVIDER_GEMINI, PROVIDER_GOOGLE, PROVIDER_STUB},
)


def normalize_provider(provider: str) -> str:
    """Normalize provider aliases (``google`` → ``gemini``)."""
    lowered = provider.strip().lower()
    if lowered == PROVIDER_GOOGLE:
        return PROVIDER_GEMINI
    return lowered