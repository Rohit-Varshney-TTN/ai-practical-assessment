"""Shared Pydantic models."""

from __future__ import annotations

from pydantic import BaseModel, Field


class AssistantHealthStatus(BaseModel):
    """Non-sensitive snapshot for readiness probes."""

    enabled: bool
    knowledge_base_configured: bool = Field(
        description="Whether the configured knowledge-base directory exists.",
    )
    vector_db_path_configured: bool = Field(
        description="Whether the vector store parent path is writable or exists.",
    )
    llm_provider: str
    llm_model: str