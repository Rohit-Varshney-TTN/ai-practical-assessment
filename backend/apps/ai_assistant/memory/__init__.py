"""Persistent conversation memory (PostgreSQL; separate from RAG and tickets)."""

from apps.ai_assistant.memory.references import extract_ticket_ids_from_text, resolve_ticket_context
from apps.ai_assistant.memory.schemas import AgentMemoryContext, ConversationSummarySnapshot
from apps.ai_assistant.memory.settings import MemorySettings, get_memory_settings

__all__ = [
    "AgentMemoryContext",
    "ConversationSummarySnapshot",
    "MemorySettings",
    "extract_ticket_ids_from_text",
    "get_memory_settings",
    "resolve_ticket_context",
]