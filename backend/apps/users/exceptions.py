"""Domain exceptions for the users app."""

from __future__ import annotations

from uuid import UUID

from apps.core.exceptions import NotFoundError


class UserNotFoundError(NotFoundError):
    """Raised when a referenced user does not exist or is not active."""

    def __init__(self, *, user_id: UUID) -> None:
        super().__init__(message=f"User {user_id} was not found.")
        self.user_id = user_id
