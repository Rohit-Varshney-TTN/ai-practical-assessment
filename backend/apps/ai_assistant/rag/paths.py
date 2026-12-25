"""Knowledge-base path helpers (static Markdown only — never ticket DB exports)."""

from __future__ import annotations

from pathlib import Path

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings


def resolve_knowledge_base_dir(settings: AssistantSettings | None = None) -> Path:
    """Return the configured knowledge-base root directory."""
    resolved = (settings or get_assistant_settings()).knowledge_base_resolved()
    return resolved