"""Validate LLM requests and responses."""

from __future__ import annotations

from apps.ai_assistant.exceptions import LLMInvalidRequestError, LLMInvalidResponseError
from apps.ai_assistant.llm.base import LLMRequest, LLMResponse


def validate_user_query(user_query: str) -> str:
    """Return a normalized user query or raise when empty."""
    normalized = user_query.strip()
    if not normalized:
        raise LLMInvalidRequestError("User query must not be empty.")
    return normalized


def validate_request(request: LLMRequest) -> None:
    """Ensure the message list includes at least one user turn with content."""
    if not request.messages:
        raise LLMInvalidRequestError("At least one message is required.")
    has_user_content = any(
        message.role == "user" and message.content.strip() for message in request.messages
    )
    if not has_user_content:
        raise LLMInvalidRequestError("At least one non-empty user message is required.")


def validate_response(response: LLMResponse) -> LLMResponse:
    """Ensure provider output is safe to return to higher layers."""
    content = response.content.strip()
    if not content:
        raise LLMInvalidResponseError("LLM returned empty content.")
    if not response.model.strip():
        raise LLMInvalidResponseError("LLM returned no model identifier.")
    return response.model_copy(update={"content": content})