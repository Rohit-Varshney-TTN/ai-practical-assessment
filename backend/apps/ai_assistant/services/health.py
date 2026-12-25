"""Non-sensitive health helpers for future API and ops checks."""

from __future__ import annotations

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.schemas.common import AssistantHealthStatus


def build_health_status(settings: AssistantSettings | None = None) -> AssistantHealthStatus:
    resolved = settings or get_assistant_settings()
    kb_path = resolved.knowledge_base_resolved()
    vector_path = resolved.vector_db_resolved()
    return AssistantHealthStatus(
        enabled=resolved.enabled,
        knowledge_base_configured=kb_path.is_dir(),
        vector_db_path_configured=vector_path.exists() or vector_path.parent.exists(),
        llm_provider=resolved.llm_provider,
        llm_model=resolved.llm_model,
    )