"""
Typed configuration for the AI assistant.

Values are loaded from environment variables (see repository-root ``.env.example``).
Secrets must never be committed or logged.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from apps.ai_assistant.exceptions import AssistantConfigurationError
from config.env import REPO_ROOT

KnowledgeBaseRoot = Path

DEFAULT_KNOWLEDGE_BASE_DIR = (
    REPO_ROOT / "data" / "support_assistant_rag_knowledge_base"
)
DEFAULT_VECTOR_DB_PATH = REPO_ROOT / "vector_data" / "chroma"


class AssistantSettings(BaseSettings):
    """Environment-backed settings for LLM, RAG, MCP, and conversation memory."""

    model_config = SettingsConfigDict(
        env_file=None,
        extra="ignore",
        case_sensitive=False,
    )

    enabled: bool = Field(default=False, validation_alias="ASSISTANT_ENABLED")

    llm_provider: str = Field(default="gemini", validation_alias="ASSISTANT_LLM_PROVIDER")
    llm_api_key: SecretStr | None = Field(default=None, validation_alias="ASSISTANT_LLM_API_KEY")
    llm_model: str = Field(
        default="gemini-3.5-flash-lite",
        validation_alias="ASSISTANT_LLM_MODEL",
    )
    llm_base_url: str | None = Field(default=None, validation_alias="ASSISTANT_LLM_BASE_URL")
    llm_timeout_seconds: float = Field(default=60.0, validation_alias="ASSISTANT_LLM_TIMEOUT_SECONDS")
    llm_max_retries: int = Field(default=2, validation_alias="ASSISTANT_LLM_MAX_RETRIES")
    llm_retry_backoff_seconds: float = Field(
        default=1.0,
        validation_alias="ASSISTANT_LLM_RETRY_BACKOFF_SECONDS",
    )

    embedding_model: str = Field(
        default="gemini-embedding-001",
        validation_alias="ASSISTANT_EMBEDDING_MODEL",
    )
    embedding_dimensions: int | None = Field(
        default=None,
        validation_alias="ASSISTANT_EMBEDDING_DIMENSIONS",
    )
    embedding_provider: str | None = Field(
        default=None,
        validation_alias="ASSISTANT_EMBEDDING_PROVIDER",
    )

    knowledge_base_dir: Path = Field(
        default=DEFAULT_KNOWLEDGE_BASE_DIR,
        validation_alias="ASSISTANT_KNOWLEDGE_BASE_DIR",
    )
    vector_db_path: Path = Field(
        default=DEFAULT_VECTOR_DB_PATH,
        validation_alias="ASSISTANT_VECTOR_DB_PATH",
    )
    vector_db_collection: str = Field(
        default="support_kb",
        validation_alias="ASSISTANT_VECTOR_DB_COLLECTION",
    )
    rag_top_k: int = Field(default=5, validation_alias="ASSISTANT_RAG_TOP_K")
    rag_max_distance: float = Field(
        default=0.85,
        validation_alias="ASSISTANT_RAG_MAX_DISTANCE",
    )
    rag_chunk_size: int = Field(default=1200, validation_alias="ASSISTANT_RAG_CHUNK_SIZE")
    rag_chunk_overlap: int = Field(default=150, validation_alias="ASSISTANT_RAG_CHUNK_OVERLAP")
    rag_min_chunk_size: int = Field(default=40, validation_alias="ASSISTANT_RAG_MIN_CHUNK_SIZE")
    knowledge_base_version: str = Field(
        default="synthetic-v1",
        validation_alias="ASSISTANT_KNOWLEDGE_BASE_VERSION",
    )

    mcp_transport: Literal["stdio", "http"] = Field(
        default="stdio",
        validation_alias="ASSISTANT_MCP_TRANSPORT",
    )
    mcp_server_command: str | None = Field(
        default=None,
        validation_alias="ASSISTANT_MCP_SERVER_COMMAND",
    )
    mcp_server_url: str | None = Field(default=None, validation_alias="ASSISTANT_MCP_SERVER_URL")
    mcp_request_timeout_seconds: float = Field(
        default=30.0,
        validation_alias="ASSISTANT_MCP_REQUEST_TIMEOUT_SECONDS",
    )
    mcp_client_mode: Literal["inprocess", "stdio"] = Field(
        default="inprocess",
        validation_alias="ASSISTANT_MCP_CLIENT_MODE",
    )

    memory_max_messages: int = Field(default=40, validation_alias="ASSISTANT_MEMORY_MAX_MESSAGES")
    memory_summary_enabled: bool = Field(
        default=True,
        validation_alias="ASSISTANT_MEMORY_SUMMARY_ENABLED",
    )
    memory_summary_threshold_messages: int = Field(
        default=30,
        validation_alias="ASSISTANT_MEMORY_SUMMARY_THRESHOLD",
    )
    memory_retention_days: int | None = Field(
        default=90,
        validation_alias="ASSISTANT_MEMORY_RETENTION_DAYS",
    )

    @field_validator("knowledge_base_dir", "vector_db_path", mode="before")
    @classmethod
    def _expand_path(cls, value: str | Path) -> Path:
        return Path(value).expanduser()

    def knowledge_base_resolved(self) -> Path:
        return self.knowledge_base_dir.resolve()

    def vector_db_resolved(self) -> Path:
        return self.vector_db_path.resolve()

    def require_enabled(self) -> None:
        if not self.enabled:
            raise AssistantConfigurationError(
                "AI assistant is disabled. Set ASSISTANT_ENABLED=1 to enable.",
            )

    def resolve_embedding_provider(self) -> str:
        """
        Embedding backend for RAG ingest/retrieval.

        When ``ASSISTANT_EMBEDDING_PROVIDER`` is unset: ``stub`` LLM uses deterministic
        offline vectors; ``gemini`` uses the Gemini embedding API.
        """
        if self.embedding_provider and self.embedding_provider.strip():
            return self.embedding_provider.strip().lower()
        from apps.ai_assistant.llm.providers import PROVIDER_STUB, normalize_provider

        if normalize_provider(self.llm_provider) == PROVIDER_STUB:
            return "deterministic"
        return normalize_provider(self.llm_provider)

    def require_llm_credentials(self) -> None:
        self.require_enabled()
        if not self.llm_api_key or not self.llm_api_key.get_secret_value().strip():
            raise AssistantConfigurationError(
                "ASSISTANT_LLM_API_KEY is required when the assistant is enabled.",
            )

    def validate_llm_configuration(self) -> None:
        """Validate provider and credentials when the assistant is enabled."""
        from apps.ai_assistant.llm.providers import (
            SUPPORTED_LLM_PROVIDERS,
            normalize_provider,
        )

        self.require_enabled()
        provider = normalize_provider(self.llm_provider)
        if provider not in SUPPORTED_LLM_PROVIDERS:
            raise AssistantConfigurationError(
                f"Unsupported LLM provider {self.llm_provider!r}.",
            )
        self.require_llm_credentials()
        if not self.llm_model.strip():
            raise AssistantConfigurationError("ASSISTANT_LLM_MODEL must not be empty.")


@lru_cache(maxsize=1)
def get_assistant_settings() -> AssistantSettings:
    """
    Return cached assistant settings (dependency injection entry point).

    Call ``get_assistant_settings.cache_clear()`` in tests after env changes.
    """
    return AssistantSettings()


def reset_assistant_settings_cache() -> None:
    """Clear the settings cache (test helper)."""
    get_assistant_settings.cache_clear()