import pandas as pd
from mcp.types import PromptArgument, PromptMessage, TextContent, GetPromptResult
from .register import register_prompt, PromptNames


@register_prompt(
    name=PromptNames.TYPE_MATCHUP_ANALYSIS,
    description="Analyze type matchups for a given team, finding coverage gaps and threats",
    arguments=[
        PromptArgument(
            name="team",
            description="Comma-separated list of Pokemon names (e.g. 'Pikachu, Charizard, Blastoise')",
            required=True,
        ),
    ],
)
async def type_matchup_analysis(arguments: dict, df: pd.DataFrame) -> GetPromptResult:
    """Genera un prompt per analizzare i matchup di tipo di un team."""
    team = arguments.get("team", "")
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
