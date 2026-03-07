"""Pokemon Evolutions MCP Server"""

import asyncio
import sys
from pathlib import Path

# Add src/ to path for internal imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

# Import del registry
from tools.register import get_all_tools, call_tool_from_registry, tool_registry

# Import connettore
from connectors.neo4j_connector import neo4j_connector

# Server definition
server = Server("pokemon-evolutions-server")


@server.list_tools()
async def list_tools() -> list[Tool]:
    """
    Lista tool
    """
    return get_all_tools()


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """
    Logica di chiamata ai tools
    """
    return await call_tool_from_registry(name, arguments, neo4j_connector)


async def async_main():
    """Avvio del server."""
    print("[START] Pokemon Evolutions MCP Server", file=sys.stderr)
    print(f"[DB] Created Connector for: {neo4j_connector.config.uri}", file=sys.stderr)
    print(f"[INFO] Registered tools: {list(tool_registry.keys())}", file=sys.stderr)
    print("[READY] Server listening on stdio\n", file=sys.stderr)

    async with stdio_server() as (read_stream, write_stream):
        await server.run(
            read_stream, write_stream, server.create_initialization_options()
        )


def main():
    """Entry point per uv/pip."""
    asyncio.run(async_main())


if __name__ == "__main__":
    main()
