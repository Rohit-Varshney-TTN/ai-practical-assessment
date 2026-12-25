"""Stdio MCP transport using the official Python MCP SDK."""

from __future__ import annotations

import logging
import os
import shlex
from contextlib import AsyncExitStack
from typing import Any

import asyncio

from mcp import ClientSession
from mcp.client.stdio import StdioServerParameters, stdio_client

from apps.ai_assistant.config import AssistantSettings, get_assistant_settings
from apps.ai_assistant.mcp.client.schemas import ToolDefinition
from apps.ai_assistant.mcp.exceptions import MCPClientTimeoutError, MCPClientUnavailableError

logger = logging.getLogger("apps.ai_assistant.mcp.client.stdio")


class StdioMCPTransport:
    """Spawn the MCP server as a subprocess and communicate over stdio."""

    def __init__(self, *, settings: AssistantSettings | None = None) -> None:
        self._settings = settings or get_assistant_settings()
        self._stack: AsyncExitStack | None = None
        self._session: ClientSession | None = None

    async def connect(self) -> None:
        command_line = self._resolve_server_command()
        env = os.environ.copy()
        token = env.get("MCP_ACCESS_TOKEN", "").strip()
        if not token:
            raise MCPClientUnavailableError("Missing MCP_ACCESS_TOKEN for stdio transport.")

        parameters = StdioServerParameters(
            command=command_line[0],
            args=command_line[1:],
            env=env,
        )
        self._stack = AsyncExitStack()
        try:
            read_stream, write_stream = await self._stack.enter_async_context(stdio_client(parameters))
            session = ClientSession(read_stream, write_stream)
            self._session = await self._stack.enter_async_context(session)
            await self._run_with_timeout(self._session.initialize())
        except Exception as exc:
            await self.disconnect()
            logger.warning("mcp_stdio_connect_failed", exc_info=True)
            raise MCPClientUnavailableError("Unable to connect to MCP server.") from exc

    async def disconnect(self) -> None:
        if self._stack is not None:
            await self._stack.aclose()
        self._stack = None
        self._session = None

    async def list_tools(self) -> list[ToolDefinition]:
        session = self._require_session()
        response = await self._run_with_timeout(session.list_tools())
        return [
            ToolDefinition(
                name=tool.name,
                description=tool.description or "",
                input_schema=dict(tool.inputSchema or {}),
            )
            for tool in response.tools
            if tool.name
        ]

    async def call_tool(self, name: str, arguments: dict[str, Any]) -> Any:
        session = self._require_session()
        return await self._run_with_timeout(session.call_tool(name, arguments))

    def _require_session(self) -> ClientSession:
        if self._session is None:
            raise MCPClientUnavailableError("MCP session is not connected.")
        return self._session

    async def _run_with_timeout(self, coroutine):  # noqa: ANN001
        timeout = self._settings.mcp_request_timeout_seconds
        try:
            return await asyncio.wait_for(coroutine, timeout=timeout)
        except TimeoutError as exc:
            raise MCPClientTimeoutError("MCP request timed out.") from exc

    def _resolve_server_command(self) -> list[str]:
        raw = self._settings.mcp_server_command or "python -m apps.ai_assistant.mcp.server.main"
        return shlex.split(raw)