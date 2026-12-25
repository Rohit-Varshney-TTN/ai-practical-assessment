"""Domain exceptions for the AI assistant package."""

from __future__ import annotations

DEFAULT_USER_MESSAGE = (
    "The assistant is temporarily unavailable. Please try again later."
)


class AssistantError(Exception):
    """Base class for assistant failures."""

    user_message: str = DEFAULT_USER_MESSAGE

    def __init__(self, message: str, *, user_message: str | None = None) -> None:
        super().__init__(message)
        if user_message is not None:
            self.user_message = user_message


class AssistantConfigurationError(AssistantError):
    """Required assistant configuration is missing or invalid."""

    user_message = "The assistant is not configured correctly."


class AssistantNotEnabledError(AssistantError):
    """Assistant feature flag is off or provider is not configured."""

    user_message = "The assistant is not enabled."


class LLMInvalidRequestError(AssistantError):
    """Client-side request validation failed."""

    user_message = "Please enter a message."


class LLMProviderError(AssistantError):
    """Upstream LLM provider returned an error (base; do not expose details)."""


class LLMUnavailableError(LLMProviderError):
    """LLM provider or network is unavailable."""

    user_message = DEFAULT_USER_MESSAGE


class LLMRequestTimeoutError(LLMProviderError):
    """LLM request exceeded the configured timeout."""

    user_message = "The assistant took too long to respond. Please try again."


class LLMRateLimitError(LLMProviderError):
    """LLM provider rate limit exceeded."""

    user_message = "The assistant is busy. Please wait a moment and try again."


class LLMInvalidResponseError(LLMProviderError):
    """Provider returned a response that failed validation."""

    user_message = "The assistant could not produce a valid response. Please try again."


class RAGError(AssistantError):
    """Knowledge retrieval or ingestion failed."""


class RAGIngestionError(RAGError):
    """Document ingestion failed."""


class RAGEmbeddingError(RAGError):
    """Embedding generation failed."""

    user_message = "Knowledge search is temporarily unavailable."


class RAGVectorStoreError(RAGError):
    """Vector database access failed."""

    user_message = "Knowledge search is temporarily unavailable."


class RAGInsufficientContextError(RAGError):
    """Retrieved context is insufficient to answer safely."""

    user_message = (
        "I could not find enough information in the knowledge base to answer that question."
    )


class MCPError(AssistantError):
    """MCP client/server communication failed."""


class MemoryError(AssistantError):
    """Conversation memory operation failed."""


class ConversationNotFoundError(MemoryError):
    """Conversation does not exist or is not accessible to the user."""

    user_message = "Conversation not found."


class PendingOperationNotFoundError(MemoryError):
    """No pending consequential operation exists for this conversation."""

    user_message = "There is no pending operation to confirm."


class PendingOperationExpiredError(MemoryError):
    """Confirmation token expired or was already consumed."""

    user_message = "The pending operation expired. Please start the request again."


class ConversationMemoryCorruptedError(MemoryError):
    """Stored memory record failed validation (logged; handled gracefully when possible)."""

    user_message = "Conversation history could not be loaded."