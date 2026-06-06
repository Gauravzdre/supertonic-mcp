"""Run the Supertonic MCP server.

Usage:
    python -m mcp_server                  # stdio (Cursor, Claude Desktop, etc.)
    python -m mcp_server --transport http --port 8765
"""

from __future__ import annotations

import argparse
import logging
import os
import sys

# Keep stdio transport clean — Cursor treats stderr noise as a failed server.
os.environ.setdefault("FASTMCP_SHOW_SERVER_BANNER", "false")
logging.disable(logging.CRITICAL)

from .server import mcp  # noqa: E402


def main() -> None:
    if len(sys.argv) == 1:
        mcp.run(transport="stdio")
        return

    parser = argparse.ArgumentParser(description="Supertonic TTS MCP server")
    parser.add_argument(
        "--transport",
        choices=["stdio", "sse", "streamable-http"],
        default="stdio",
        help="MCP transport (default: stdio for IDE integration)",
    )
    parser.add_argument("--host", default="127.0.0.1", help="Host for HTTP transports")
    parser.add_argument("--port", type=int, default=8765, help="Port for HTTP transports")
    args = parser.parse_args()

    if args.transport == "stdio":
        mcp.run(transport="stdio")
    else:
        mcp.settings.host = args.host
        mcp.settings.port = args.port
        mcp.run(transport=args.transport)


if __name__ == "__main__":
    main()
