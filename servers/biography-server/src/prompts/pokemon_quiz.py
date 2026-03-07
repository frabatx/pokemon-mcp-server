import random

from mcp.types import PromptArgument, PromptMessage, TextContent, GetPromptResult
from .register import register_prompt, PromptNames, BiographiesDict


@register_prompt(
    name=PromptNames.POKEMON_QUIZ,
    description="Interactive quiz: guess the Pokemon from its biography excerpt",
    arguments=[
        PromptArgument(
            name="difficulty",
            description="Quiz difficulty: easy (long excerpt), medium, hard (short excerpt)",
            required=False,
        ),
    ],
)
async def pokemon_quiz(arguments: dict, bios: BiographiesDict) -> GetPromptResult:
    """Genera un quiz Pokemon con excerpt dalla biografia."""
    difficulty = arguments.get("difficulty", "medium")
    excerpt_lengths = {"easy": 400, "medium": 200, "hard": 80}
    length = excerpt_lengths.get(difficulty, 200)

    bio = random.choice(list(bios.values()))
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
