"""Pydantic schemas for MCP tool inputs and responses."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, Field, field_validator

from apps.core.enums import TicketPriority, TicketStatus


class ToolErrorBody(BaseModel):
    code: str
    message: str


class ToolEnvelope(BaseModel):
    success: bool
    data: dict[str, Any] | None = None
    error: ToolErrorBody | None = None


class DuplicateTicketSummary(BaseModel):
    id: str
    title: str
    status: str
    priority: str


class ConfirmationSummary(BaseModel):
    confirmation_token: str
    operation: str
    summary: str
    expires_in_seconds: int


class CreateTicketInput(BaseModel):
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    priority: TicketPriority = TicketPriority.MEDIUM
    confirmation_token: str | None = None

    @field_validator("title", "description")
    @classmethod
    def strip_required(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("must not be empty")
        return normalized


class UpdateTicketStatusInput(BaseModel):
    ticket_id: str
    status: TicketStatus
    confirmation_token: str | None = None


class AddCommentInput(BaseModel):
    ticket_id: str
    comment: str = Field(min_length=1)

    @field_validator("comment")
    @classmethod
    def strip_comment(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("must not be empty")
        return normalized


class SearchTicketsInput(BaseModel):
    query: str = Field(min_length=1)

    @field_validator("query")
    @classmethod
    def strip_query(cls, value: str) -> str:
        normalized = value.strip()
        if not normalized:
            raise ValueError("must not be empty")
        return normalized


class GetTicketDetailsInput(BaseModel):
    ticket_id: str


ConfirmationStatus = Literal["confirmation_required", "completed", "duplicate_review"]