"""
Prompts package per Statistics Server.
Auto-registrazione di tutti i prompts all'import.
"""

# Export del registry
from .register import (
    prompt_registry,
    get_all_prompts,
    get_prompt_from_registry,
)

# Import dei prompts - auto-registrazione tramite decorator
from . import build_team
from . import type_matchup_analysis
from . import counter_finder
