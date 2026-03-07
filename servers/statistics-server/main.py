"""Pokemon Statistics MCP Server"""

import asyncio
import sys
from pathlib import Path

# Add src/ to path for internal imports
sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import (
    Tool, TextContent,
    Resource,
    Prompt, PromptArgument, PromptMessage, GetPromptResult,
)

# Import del registry
from tools.register import get_all_tools, call_tool_from_registry, tool_registry

# Import dati
from utils.load_data import STATISTICS_PATH, STATISTICS

# Server definition
server = Server("pokemon-statistics-server")


# ============================================================
# TOOLS
# ============================================================

@server.list_tools()
async def list_tools() -> list[Tool]:
    return get_all_tools()


@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    return await call_tool_from_registry(name, arguments, STATISTICS)


# ============================================================
# RESOURCES
# ============================================================

# Type effectiveness chart
TYPE_CHART = {
    "Normal":   {"weak": ["Fighting"], "immune": ["Ghost"], "resist": []},
    "Fire":     {"weak": ["Water", "Ground", "Rock"], "immune": [], "resist": ["Fire", "Grass", "Ice", "Bug", "Steel", "Fairy"]},
    "Water":    {"weak": ["Electric", "Grass"], "immune": [], "resist": ["Fire", "Water", "Ice", "Steel"]},
    "Electric": {"weak": ["Ground"], "immune": [], "resist": ["Electric", "Flying", "Steel"]},
    "Grass":    {"weak": ["Fire", "Ice", "Poison", "Flying", "Bug"], "immune": [], "resist": ["Water", "Electric", "Grass", "Ground"]},
    "Ice":      {"weak": ["Fire", "Fighting", "Rock", "Steel"], "immune": [], "resist": ["Ice"]},
    "Fighting": {"weak": ["Flying", "Psychic", "Fairy"], "immune": [], "resist": ["Bug", "Rock", "Dark"]},
    "Poison":   {"weak": ["Ground", "Psychic"], "immune": [], "resist": ["Grass", "Fighting", "Poison", "Bug", "Fairy"]},
    "Ground":   {"weak": ["Water", "Grass", "Ice"], "immune": ["Electric"], "resist": ["Poison", "Rock"]},
    "Flying":   {"weak": ["Electric", "Ice", "Rock"], "immune": ["Ground"], "resist": ["Grass", "Fighting", "Bug"]},
    "Psychic":  {"weak": ["Bug", "Ghost", "Dark"], "immune": [], "resist": ["Fighting", "Psychic"]},
    "Bug":      {"weak": ["Fire", "Flying", "Rock"], "immune": [], "resist": ["Grass", "Fighting", "Ground"]},
    "Rock":     {"weak": ["Water", "Grass", "Fighting", "Ground", "Steel"], "immune": [], "resist": ["Normal", "Fire", "Poison", "Flying"]},
    "Ghost":    {"weak": ["Ghost", "Dark"], "immune": ["Normal", "Fighting"], "resist": ["Poison", "Bug"]},
    "Dragon":   {"weak": ["Ice", "Dragon", "Fairy"], "immune": [], "resist": ["Fire", "Water", "Electric", "Grass"]},
    "Dark":     {"weak": ["Fighting", "Bug", "Fairy"], "immune": ["Psychic"], "resist": ["Ghost", "Dark"]},
    "Steel":    {"weak": ["Fire", "Fighting", "Ground"], "immune": ["Poison"], "resist": ["Normal", "Grass", "Ice", "Flying", "Psychic", "Bug", "Rock", "Dragon", "Steel", "Fairy"]},
    "Fairy":    {"weak": ["Poison", "Steel"], "immune": ["Dragon"], "resist": ["Fighting", "Bug", "Dark"]},
}


@server.list_resources()
async def list_resources() -> list[Resource]:
    return [
        Resource(
            uri="pokemon://stats/types",
            name="Pokemon Types",
            description="Complete list of all 18 Pokemon types",
            mimeType="text/plain",
        ),
        Resource(
            uri="pokemon://stats/generations",
            name="Pokemon Generations",
            description="All generations with Pokedex number ranges and Pokemon count",
            mimeType="text/markdown",
        ),
        Resource(
            uri="pokemon://stats/type-chart",
            name="Type Effectiveness Chart",
            description="Complete type effectiveness chart: weaknesses, resistances, and immunities for all 18 types",
            mimeType="text/markdown",
        ),
        Resource(
            uri="pokemon://stats/schema",
            name="Data Schema",
            description="All available columns in the statistics dataset with their types",
            mimeType="text/markdown",
        ),
    ]


@server.read_resource()
async def read_resource(uri: str) -> str:
    uri_str = str(uri)

    if uri_str == "pokemon://stats/types":
        types = sorted(STATISTICS["type1"].unique().tolist())
        return "\n".join(types)

    if uri_str == "pokemon://stats/generations":
        lines = ["# Pokemon Generations\n"]
        for gen in sorted(STATISTICS["generation"].unique()):
            gen_df = STATISTICS[STATISTICS["generation"] == gen]
            min_dex = gen_df["pokedex_number"].min()
            max_dex = gen_df["pokedex_number"].max()
            count = len(gen_df)
            lines.append(f"- **Gen {gen}**: #{min_dex}-#{max_dex} ({count} Pokemon)")
        return "\n".join(lines)

    if uri_str == "pokemon://stats/type-chart":
        lines = ["# Type Effectiveness Chart\n"]
        for type_name, info in sorted(TYPE_CHART.items()):
            lines.append(f"## {type_name}")
            lines.append(f"- **Weak to:** {', '.join(info['weak']) or 'None'}")
            lines.append(f"- **Resists:** {', '.join(info['resist']) or 'None'}")
            lines.append(f"- **Immune to:** {', '.join(info['immune']) or 'None'}")
            lines.append("")
        return "\n".join(lines)

    if uri_str == "pokemon://stats/schema":
        lines = ["# Statistics Dataset Schema\n"]
        lines.append(f"Total Pokemon: {len(STATISTICS)}")
        lines.append(f"Total columns: {len(STATISTICS.columns)}\n")
        for col in STATISTICS.columns:
            dtype = str(STATISTICS[col].dtype)
            non_null = STATISTICS[col].notna().sum()
            lines.append(f"- `{col}` ({dtype}) - {non_null} non-null values")
        return "\n".join(lines)

    return f"Unknown resource: {uri_str}"


# ============================================================
# PROMPTS
# ============================================================

@server.list_prompts()
async def list_prompts() -> list[Prompt]:
    return [
        Prompt(
            name="build-team",
            description="Build a competitive team of 6 Pokemon with balanced type coverage",
            arguments=[
                PromptArgument(
                    name="strategy",
                    description="Team strategy: offensive, defensive, or balanced",
                    required=False,
                ),
                PromptArgument(
                    name="generation",
                    description="Limit to a specific generation (1-7), or 'all'",
                    required=False,
                ),
                PromptArgument(
                    name="ban_legendary",
                    description="Exclude legendary Pokemon (true/false)",
                    required=False,
                ),
            ],
        ),
        Prompt(
            name="type-matchup-analysis",
            description="Analyze type matchups for a given team, finding coverage gaps and threats",
            arguments=[
                PromptArgument(
                    name="team",
                    description="Comma-separated list of Pokemon names (e.g. 'Pikachu, Charizard, Blastoise')",
                    required=True,
                ),
            ],
        ),
        Prompt(
            name="counter-finder",
            description="Find the best counters for an opponent's Pokemon or team",
            arguments=[
                PromptArgument(
                    name="opponent",
                    description="Comma-separated list of opponent Pokemon names",
                    required=True,
                ),
            ],
        ),
    ]


@server.get_prompt()
async def get_prompt(name: str, arguments: dict | None = None) -> GetPromptResult:
    args = arguments or {}

    if name == "build-team":
        strategy = args.get("strategy", "balanced")
        generation = args.get("generation", "all")
        ban_legendary = args.get("ban_legendary", "false")

        return GetPromptResult(
            description=f"Build a {strategy} team",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=(
                            f"Build me a competitive team of 6 Pokemon.\n\n"
                            f"**Strategy:** {strategy}\n"
                            f"**Generation:** {generation}\n"
                            f"**Ban legendaries:** {ban_legendary}\n\n"
                            f"Use the available tools step by step:\n"
                            f"1. Use `get_pokemon_by_generation` to see candidates\n"
                            f"2. Use `aggregate_stats_by_type` to understand type distributions\n"
                            f"3. Pick initial Pokemon, then use `get_resistances_and_weaknesses` for each\n"
                            f"4. Use `compare_pokemon_head_to_head` to choose between similar candidates\n"
                            f"5. Verify the final team has good type coverage with `calculate_type_effectiveness`\n\n"
                            f"For each chosen Pokemon, explain why it fits the team. "
                            f"At the end, show a summary table with stats and type coverage."
                        ),
                    ),
                ),
            ],
        )

    if name == "type-matchup-analysis":
        team = args.get("team", "")
        pokemon_names = [p.strip() for p in team.split(",")]

        return GetPromptResult(
            description=f"Type matchup analysis for {len(pokemon_names)} Pokemon",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=(
                            f"Analyze the type matchups for this team: {', '.join(pokemon_names)}\n\n"
                            f"Use the tools step by step:\n"
                            f"1. `get_pokemon_stats` for each Pokemon to see their types\n"
                            f"2. `get_resistances_and_weaknesses` for each to map defensive coverage\n"
                            f"3. `calculate_type_effectiveness` to check offensive coverage\n\n"
                            f"Then provide:\n"
                            f"- **Coverage map**: which types are covered offensively and defensively\n"
                            f"- **Gaps**: types that threaten multiple team members\n"
                            f"- **Suggestions**: Pokemon that could replace weak links"
                        ),
                    ),
                ),
            ],
        )

    if name == "counter-finder":
        opponent = args.get("opponent", "")
        opponent_names = [p.strip() for p in opponent.split(",")]

        return GetPromptResult(
            description=f"Counter-finder for {len(opponent_names)} opponent Pokemon",
            messages=[
                PromptMessage(
                    role="user",
                    content=TextContent(
                        type="text",
                        text=(
                            f"Find the best counters for these opponent Pokemon: {', '.join(opponent_names)}\n\n"
                            f"Use the tools:\n"
                            f"1. `get_pokemon_stats` for each opponent to know their types and stats\n"
                            f"2. `get_resistances_and_weaknesses` to find their weaknesses\n"
                            f"3. `find_pokemon_resistant_to_types` to find Pokemon that resist the opponents\n"
                            f"4. `get_top_pokemon_by_stat` to find strong attackers of the right type\n"
                            f"5. `compare_pokemon_head_to_head` to verify your counter picks\n\n"
                            f"For each opponent, suggest 2-3 counters with reasoning."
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
    print("[START] Pokemon Statistics MCP Server", file=sys.stderr)
    print(f"[DATA] Loaded from: {STATISTICS_PATH}", file=sys.stderr)
    print(f"[INFO] Pokemon available: {len(STATISTICS)}", file=sys.stderr)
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
