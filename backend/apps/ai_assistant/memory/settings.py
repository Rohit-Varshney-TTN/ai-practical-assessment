"""Memory-specific settings derived from assistant configuration."""

from __future__ import annotations

from dataclasses import dataclass

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings


@dataclass(frozen=True, slots=True)
class MemorySettings:
    max_messages: int
    summary_enabled: bool
    summary_threshold_messages: int
    retention_days: int | None


def get_memory_settings(settings: AssistantSettings | None = None) -> MemorySettings:
    resolved = settings or get_assistant_settings()
    retention = resolved.memory_retention_days
    if retention is not None and retention <= 0:
        retention = None
    return MemorySettings(
        max_messages=resolved.memory_max_messages,
        summary_enabled=resolved.memory_summary_enabled,
        summary_threshold_messages=resolved.memory_summary_threshold_messages,
        retention_days=retention,
    )