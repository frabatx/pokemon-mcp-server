"""
Resources package per Biography Server.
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
from . import pokemon_list
from . import pokemon_biography
