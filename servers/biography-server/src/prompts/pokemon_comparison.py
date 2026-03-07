from mcp.types import PromptArgument, PromptMessage, TextContent, GetPromptResult
from .register import register_prompt, PromptNames, BiographiesDict


@register_prompt(
    name=PromptNames.POKEMON_COMPARISON,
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
)
async def pokemon_comparison(arguments: dict, bios: BiographiesDict) -> GetPromptResult:
    """Genera un prompt per confrontare due Pokemon."""
    p1 = arguments.get("pokemon1", "Pikachu")
    p2 = arguments.get("pokemon2", "Charizard")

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
