"""Security helpers for the AI assistant (trust boundaries, audit)."""

from apps.ai_assistant.security.audit import (
    log_assistant_chat,
    log_assistant_confirmation,
    log_mcp_tool_invocation,
)
from apps.ai_assistant.security.trust_boundary import (
    UNTRUSTED_DATA_NOTICE,
    wrap_untrusted_data,
)

__all__ = [
    "UNTRUSTED_DATA_NOTICE",
    "log_assistant_chat",
    "log_assistant_confirmation",
    "log_mcp_tool_invocation",
    "wrap_untrusted_data",
]