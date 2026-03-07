from mcp.types import PromptArgument, PromptMessage, TextContent, GetPromptResult
from .register import register_prompt, PromptNames, BiographiesDict


@register_prompt(
    name=PromptNames.EVOLUTION_STORY,
    description="Generate a narrative story about a Pokemon's evolution journey",
    arguments=[
        PromptArgument(
            name="pokemon_name",
            description="Pokemon name to tell the evolution story of",
            required=True,
        ),
    ],
)
async def evolution_story(arguments: dict, bios: BiographiesDict) -> GetPromptResult:
    """Genera un prompt per raccontare la storia evolutiva di un Pokemon."""
    pokemon = arguments.get("pokemon_name", "Charmander")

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
