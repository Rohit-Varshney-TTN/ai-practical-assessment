"""LLM client protocol and DTOs."""

from __future__ import annotations

from typing import Literal, Protocol, runtime_checkable

from pydantic import BaseModel, Field

Role = Literal["system", "user", "assistant", "tool"]


class LLMMessage(BaseModel):
    role: Role
    content: str


class LLMRequest(BaseModel):
    messages: list[LLMMessage]
    model: str | None = None
    temperature: float = Field(default=0.2, ge=0.0, le=2.0)
    max_output_tokens: int | None = Field(default=None, ge=1)


class LLMResponse(BaseModel):
    content: str
    model: str
    finish_reason: str | None = None


@runtime_checkable
class LLMClient(Protocol):
    """Async-capable LLM client interface."""

    async def acomplete(self, request: LLMRequest) -> LLMResponse:
        """Generate a completion for the given messages."""
        ...