"""Pokemon Biography MCP Server"""

import asyncio
import sys
from pathlib import Path

# Add src/ to path for internal imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool, TextContent,
    Resource, ResourceTemplate,
    Prompt, PromptArgument, PromptMessage, GetPromptResult,
)

# Import del registry
from tools.register import get_all_tools, call_tool_from_registry, tool_registry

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
    return [
        Resource(
            uri="pokemon://biography/list",
            name="Pokemon List",
            description="Complete list of all 809 available Pokemon names",
            mimeType="text/plain",
        ),
    ]


@server.list_resource_templates()
async def list_resource_templates() -> list[ResourceTemplate]:
    return [
        ResourceTemplate(
            uriTemplate="pokemon://biography/{name}",
            name="Pokemon Biography",
            description="Get the biography of a specific Pokemon by name",
            mimeType="text/markdown",
        ),
    ]


@server.read_resource()
async def read_resource(uri: str) -> str:
    uri_str = str(uri)

    if uri_str == "pokemon://biography/list":
        pokemon_list = sorted([bio["name"] for bio in BIOGRAPHIES.values()])
        return "\n".join(pokemon_list)

    if uri_str.startswith("pokemon://biography/"):
        name = uri_str.replace("pokemon://biography/", "").lower()
        if name in BIOGRAPHIES:
            bio = BIOGRAPHIES[name]
            return f"# {bio['name']}\n\n{bio['bio']}"
        return f"Pokemon '{name}' not found."

    return f"Unknown resource: {uri_str}"


# ============================================================
# PROMPTS
# ============================================================

@server.list_prompts()
async def list_prompts() -> list[Prompt]:
    return [
        Prompt(
            name="pokemon-quiz",
            description="Interactive quiz: guess the Pokemon from its biography excerpt",
            arguments=[
                PromptArgument(
                    name="difficulty",
                    description="Quiz difficulty: easy (long excerpt), medium, hard (short excerpt)",
                    required=False,
                ),
            ],
        ),
        Prompt(
            name="pokemon-comparison",
            description="Detailed comparison between two Pokemon based on their biographies",
            arguments=[
                PromptArgument(
                    name="pokemon1",
                    description="First Pokemon name",
                    required=True,
                ),
                PromptArgument(
                    name="pokemon2",
                    description="Second Pokemon name",
                    required=True,
                ),
            ],
        ),
        Prompt(
            name="evolution-story",
            description="Generate a narrative story about a Pokemon's evolution journey",
            arguments=[
                PromptArgument(
                    name="pokemon_name",
                    description="Pokemon name to tell the evolution story of",
                    required=True,
                ),
            ],
        ),
    ]


@server.get_prompt()
async def get_prompt(name: str, arguments: dict | None = None) -> GetPromptResult:
    args = arguments or {}

    if name == "pokemon-quiz":
        difficulty = args.get("difficulty", "medium")
        excerpt_lengths = {"easy": 400, "medium": 200, "hard": 80}
        length = excerpt_lengths.get(difficulty, 200)

        import random
        bio = random.choice(list(BIOGRAPHIES.values()))
        excerpt = bio["bio"][:length] + "..."

        return GetPromptResult(
            description=f"Pokemon Quiz ({difficulty})",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=(
                            f"Let's play a Pokemon quiz! Here's a biography excerpt "
                            f"(difficulty: {difficulty}):\n\n"
                            f'"{excerpt}"\n\n'
                            f"Which Pokemon is this? Give me 3 guesses with your reasoning, "
                            f"then reveal the answer. Use the search_biography tool to verify."
                        ),
                    ),
                ),
            ],
        )

    if name == "pokemon-comparison":
        p1 = args.get("pokemon1", "Pikachu")
        p2 = args.get("pokemon2", "Charizard")
        return GetPromptResult(
            description=f"Comparison: {p1} vs {p2}",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=(
                            f"Compare {p1} and {p2} in detail. "
                            f"Use the search_biography tool to get both biographies, "
                            f"then analyze:\n"
                            f"1. Physical characteristics\n"
                            f"2. Habitat and behavior\n"
                            f"3. Notable abilities\n"
                            f"4. Evolutionary traits\n"
                            f"5. Your verdict: which one is more interesting and why?"
                        ),
                    ),
                ),
            ],
        )

    if name == "evolution-story":
        pokemon = args.get("pokemon_name", "Charmander")
        return GetPromptResult(
            description=f"Evolution Story: {pokemon}",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=(
                            f"Tell me the evolution story of {pokemon} as a narrative. "
                            f"Use the search_biography and search_biography_fulltext tools "
                            f"to gather information about {pokemon} and its evolutions. "
                            f"Then write an engaging story covering:\n"
                            f"1. The Pokemon's origins and early life\n"
                            f"2. Key moments that trigger evolution\n"
                            f"3. How its biology changes through each stage\n"
                            f"4. What it becomes at its final form\n"
                            f"Write it like a nature documentary narrator."
                        ),
                    ),
                ),
            ],
        )

    raise ValueError(f"Prompt '{name}' not found")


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
