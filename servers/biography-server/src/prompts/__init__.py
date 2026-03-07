"""
Prompts package per Biography Server.
Auto-registrazione di tutti i prompts all'import.
"""

# Export del registry
from .register import (
    prompt_registry,
    get_all_prompts,
    get_prompt_from_registry,
)

# Import dei prompts - auto-registrazione tramite decorator
from . import pokemon_quiz
from . import pokemon_comparison
from . import evolution_story
