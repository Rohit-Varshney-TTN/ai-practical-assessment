"""
MCP server process entrypoint.

Usage (stdio — default for local orchestrators):
    python -m apps.ai_assistant.mcp.server.main

HTTP transport (optional):
    MCP_TRANSPORT=http python -m apps.ai_assistant.mcp.server.main
"""

from __future__ import annotations

import logging
import os
import sys

import django


def _setup_django() -> None:
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")
    django.setup()


def main() -> None:
    logging.basicConfig(level=os.environ.get("LOG_LEVEL", "INFO"))
    _setup_django()

    from apps.ai_assistant.mcp.server.app import build_mcp_server

    transport = os.environ.get("MCP_TRANSPORT", os.environ.get("ASSISTANT_MCP_TRANSPORT", "stdio"))
    server = build_mcp_server()
    if transport == "http":
        server.run(transport="streamable-http")
    else:
        server.run(transport="stdio")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)