"""MCP tool-layer errors (safe for clients; no internal details)."""

from __future__ import annotations

from apps.ai_assistant.exceptions import MCPError


class MCPAuthorizationError(MCPError):
    user_message = "You are not authorized to perform this action."


class MCPValidationError(MCPError):
    user_message = "The request could not be processed. Check the input and try again."


class MCPNotFoundError(MCPError):
    user_message = "The requested resource was not found."


class MCPConfirmationError(MCPError):
    user_message = "Confirmation is invalid or expired. Please request the action again."


class MCPServiceUnavailableError(MCPError):
    user_message = "The service is temporarily unavailable. Please try again later."


class MCPClientError(MCPError):
    user_message = (
        "Ticket services are temporarily unavailable. Please try again later."
    )


class MCPClientUnavailableError(MCPClientError):
    user_message = (
        "Ticket services are temporarily unavailable. Please try again later."
    )


class MCPClientTimeoutError(MCPClientError):
    user_message = "Ticket services timed out. Please try again later."


class MCPClientValidationError(MCPValidationError):
    user_message = "The tool request could not be validated."