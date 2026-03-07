import pandas as pd
from mcp.types import PromptArgument, PromptMessage, TextContent, GetPromptResult
from .register import register_prompt, PromptNames


@register_prompt(
    name=PromptNames.COUNTER_FINDER,
    description="Find the best counters for an opponent's Pokemon or team",
    arguments=[
        PromptArgument(
            name="opponent",
            description="Comma-separated list of opponent Pokemon names",
            required=True,
        ),
    ],
)
async def counter_finder(arguments: dict, df: pd.DataFrame) -> GetPromptResult:
    """Genera un prompt per trovare i counter di un team avversario."""
    opponent = arguments.get("opponent", "")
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
