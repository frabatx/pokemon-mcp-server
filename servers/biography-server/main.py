"""Pokemon Biography MCP Server"""

import asyncio
import sys
from pathlib import Path

# Add src/ to path for internal imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent, Resource, ResourceTemplate, Prompt, GetPromptResult

# Import dei registry
from tools.register import get_all_tools, call_tool_from_registry, tool_registry
from resources.register import get_all_resources, get_all_resource_templates, read_resource_from_registry
from prompts.register import get_all_prompts, get_prompt_from_registry

# Import dati
from utils.load_data import BIOGRAPHIES_PATH, BIOGRAPHIES

# Server definition
server = Server("pokemon-biography-server")


# ============================================================
# TOOLS
# ============================================================

@server.list_tools()
async def list_tools() -> list[Tool]:
    return get_all_tools()


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    return await call_tool_from_registry(name, arguments, BIOGRAPHIES)


# ============================================================
# RESOURCES
# ============================================================

@server.list_resources()
async def list_resources() -> list[Resource]:
    return get_all_resources()


@server.list_resource_templates()
async def list_resource_templates() -> list[ResourceTemplate]:
    return get_all_resource_templates()


@server.read_resource()
async def read_resource(uri: str) -> str:
    return await read_resource_from_registry(uri, BIOGRAPHIES)


# ============================================================
# PROMPTS
# ============================================================

@server.list_prompts()
async def list_prompts() -> list[Prompt]:
    return get_all_prompts()


@server.get_prompt()
async def get_prompt(name: str, arguments: dict | None = None) -> GetPromptResult:
    return await get_prompt_from_registry(name, arguments, BIOGRAPHIES)


# ============================================================
# MAIN
# ============================================================

async def async_main():
    """Avvio del server."""
    print("[START] Pokemon Biography MCP Server", file=sys.stderr)
    print(f"[DATA] Loaded from: {BIOGRAPHIES_PATH}", file=sys.stderr)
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
