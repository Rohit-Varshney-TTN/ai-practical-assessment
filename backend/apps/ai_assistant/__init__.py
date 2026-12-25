"""
AI support assistant — RAG, MCP tools, memory, and agent orchestration.

Business logic lives in ``services`` and ``agents``; HTTP wiring will live in
``api`` (added in a later phase). Configuration is read via
``apps.ai_assistant.config``.
"""

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings

__all__ = ["AssistantSettings", "get_assistant_settings"]