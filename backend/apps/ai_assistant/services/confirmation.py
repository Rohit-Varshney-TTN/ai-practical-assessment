"""Server-side validation for pending assistant operations."""

from __future__ import annotations

from typing import Any

from apps.ai_assistant.agents.state import PendingOperation
from apps.ai_assistant.exceptions import PendingOperationExpiredError, PendingOperationNotFoundError
from apps.ai_assistant.mcp.confirmation import ConfirmationStore
from apps.ai_assistant.mcp.exceptions import MCPConfirmationError
from apps.users.models import User


def serialize_pending_operation(raw: dict[str, Any] | None) -> dict[str, Any] | None:
    """Public pending-operation shape (no tool arguments)."""
    if not raw:
        return None
    pending = PendingOperation.model_validate(raw)
    return {
        "tool_name": pending.tool_name,
        "summary": pending.summary,
        "status": pending.status,
    }


def validate_pending_for_user(*, user: User, pending: PendingOperation) -> None:
    if not pending.confirmation_token:
        raise PendingOperationNotFoundError("Missing confirmation token.")
    store = ConfirmationStore()
    try:
        store.validate(
            user_id=user.id,
            token=pending.confirmation_token,
            operation=pending.tool_name,
        )
    except MCPConfirmationError as exc:
        raise PendingOperationExpiredError(str(exc)) from exc