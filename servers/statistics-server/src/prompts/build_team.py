import pandas as pd
from mcp.types import PromptArgument, PromptMessage, TextContent, GetPromptResult
from .register import register_prompt, PromptNames


@register_prompt(
    name=PromptNames.BUILD_TEAM,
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
)
async def build_team(arguments: dict, df: pd.DataFrame) -> GetPromptResult:
    """Genera un prompt per costruire un team competitivo."""
    strategy = arguments.get("strategy", "balanced")
    generation = arguments.get("generation", "all")
    ban_legendary = arguments.get("ban_legendary", "false")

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
