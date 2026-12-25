"""Resolve the authenticated user from a trusted context (never from LLM args)."""

from __future__ import annotations

import contextvars
import logging
import os
from collections.abc import Iterator
from contextlib import contextmanager

from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.tokens import AccessToken

from apps.ai_assistant.mcp.exceptions import MCPAuthorizationError, MCPServiceUnavailableError
from apps.users.models import User
from apps.users.selectors import get_user_by_id

logger = logging.getLogger("apps.ai_assistant.mcp.auth")

_mcp_user: contextvars.ContextVar[User | None] = contextvars.ContextVar("mcp_user", default=None)


def get_trusted_user() -> User:
    """
    Return the active user for MCP tool execution.

    Priority:
    1. Context variable set by the trusted MCP host (tests / orchestrator).
    2. ``MCP_ACCESS_TOKEN`` environment variable (JWT access token).
    """
    bound = _mcp_user.get()
    if bound is not None:
        if not bound.is_active:
            raise MCPAuthorizationError("User account is inactive.")
        return bound

    token = os.environ.get("MCP_ACCESS_TOKEN", "").strip()
    if not token:
        raise MCPAuthorizationError("Missing trusted authentication context.")

    return _user_from_jwt(token)


def _user_from_jwt(token: str) -> User:
    try:
        access = AccessToken(token)
        user_id = access.get("user_id")
        if user_id is None:
            raise MCPAuthorizationError("Invalid access token.")
        user = get_user_by_id(user_id=user_id, active_only=True)
        if user is None:
            raise MCPAuthorizationError("User is not permitted to use assistant tools.")
        return user
    except TokenError as exc:
        logger.info("mcp_jwt_validation_failed")
        raise MCPAuthorizationError("Invalid or expired access token.") from exc
    except MCPAuthorizationError:
        raise
    except Exception as exc:
        logger.warning("mcp_auth_unexpected_failure", exc_info=True)
        raise MCPServiceUnavailableError("Authentication service unavailable.") from exc


@contextmanager
def mcp_user_context(user: User) -> Iterator[None]:
    """Bind a user for the duration of a test or orchestrated tool batch."""
    token = _mcp_user.set(user)
    try:
        yield
    finally:
        _mcp_user.reset(token)


def reset_mcp_user_context() -> None:
    _mcp_user.set(None)