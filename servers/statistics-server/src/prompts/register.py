"""
Registry system per i Prompts MCP.
Stesso pattern del tool registry: decorator + auto-discovery.
"""
from typing import Any, Callable, Awaitable
from dataclasses import dataclass
from enum import StrEnum

import pandas as pd
from mcp.types import Prompt, PromptArgument, GetPromptResult

# Type aliases
type StatsDataFrame = pd.DataFrame
type PromptFn = Callable[..., Awaitable[GetPromptResult]]


class PromptNames(StrEnum):
    """Enum centralizzato con tutti i nomi dei prompts."""
    BUILD_TEAM = "build-team"
    TYPE_MATCHUP_ANALYSIS = "type-matchup-analysis"
    COUNTER_FINDER = "counter-finder"


@dataclass
class PromptMetadata:
    """Metadata di un prompt MCP."""
    name: str
    description: str
    arguments: list[PromptArgument]


@dataclass
class RegisteredPrompt:
    """Prompt registrato completo di funzione e metadata."""
    func: PromptFn
    metadata: PromptMetadata


# Registry globale: name -> RegisteredPrompt
prompt_registry: dict[str, RegisteredPrompt] = {}


def register_prompt(
    name: PromptNames | str,
    description: str,
    arguments: list[PromptArgument] | None = None,
) -> Callable[[PromptFn], PromptFn]:
    """
    Decorator per registrare un prompt con i suoi metadata.

    Usage:
        @register_prompt(
            name=PromptNames.BUILD_TEAM,
            description="Build a competitive team",
            arguments=[...],
        )
        async def build_team(arguments: dict, df: pd.DataFrame) -> GetPromptResult:
            ...
    """
    def decorator(fn: PromptFn) -> PromptFn:
        metadata = PromptMetadata(
            name=str(name),
            description=description,
            arguments=arguments or [],
        )
        prompt_registry[str(name)] = RegisteredPrompt(
            func=fn,
            metadata=metadata,
        )
        return fn

    return decorator


def get_all_prompts() -> list[Prompt]:
    """Genera la lista di Prompt MCP dal registry."""
    return [
        Prompt(
            name=reg.metadata.name,
            description=reg.metadata.description,
            arguments=reg.metadata.arguments or None,
        )
        for reg in prompt_registry.values()
    ]


async def get_prompt_from_registry(
    name: str,
    arguments: dict | None,
    stats_df: StatsDataFrame,
) -> GetPromptResult:
    """Esegue un prompt dal registry con dispatch automatico."""
    if name not in prompt_registry:
        raise ValueError(f"Prompt '{name}' not found")

    registered = prompt_registry[name]
    return await registered.func(arguments or {}, stats_df)
