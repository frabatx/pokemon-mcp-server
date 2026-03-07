"""
Resources package per Statistics Server.
Auto-registrazione di tutte le resources all'import.
"""

# Export del registry
from .register import (
    resource_registry,
    get_all_resources,
    get_all_resource_templates,
    read_resource_from_registry,
)

# Import delle resources - auto-registrazione tramite decorator
from . import pokemon_types
from . import pokemon_generations
from . import type_chart
from . import data_schema
