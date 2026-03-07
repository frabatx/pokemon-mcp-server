"""
Registry system per le Resources MCP.
Stesso pattern del tool registry: decorator + auto-discovery.
"""
from typing import Any, Callable, Awaitable
from dataclasses import dataclass, field
from enum import StrEnum

from mcp.types import Resource, ResourceTemplate

# Type aliases
type BiographiesDict = dict[str, dict[str, str]]
type ResourceFn = Callable[..., Awaitable[str]]


class ResourceNames(StrEnum):
    """Enum centralizzato con tutti i nomi delle resources."""
    POKEMON_LIST = "pokemon://biography/list"
    POKEMON_BIOGRAPHY = "pokemon://biography/{name}"


@dataclass
class ResourceMetadata:
    """Metadata di una resource MCP."""
    uri: str
    name: str
    description: str
    mime_type: str = "text/plain"
    is_template: bool = False


@dataclass
class RegisteredResource:
    """Resource registrata completa di funzione e metadata."""
    func: ResourceFn
    metadata: ResourceMetadata


# Registry globale: uri -> RegisteredResource
resource_registry: dict[str, RegisteredResource] = {}


def register_resource(
    uri: ResourceNames | str,
    name: str,
    description: str,
    mime_type: str = "text/plain",
    is_template: bool = False,
) -> Callable[[ResourceFn], ResourceFn]:
    """
    Decorator per registrare una resource con i suoi metadata.

    Usage:
        @register_resource(
            uri=ResourceNames.POKEMON_LIST,
            name="Pokemon List",
            description="Complete list of all available Pokemon",
        )
        async def pokemon_list(bios: dict) -> str:
            ...

    Per template resources:
        @register_resource(
            uri=ResourceNames.POKEMON_BIOGRAPHY,
            name="Pokemon Biography",
            description="Biography of a specific Pokemon",
            is_template=True,
        )
        async def pokemon_biography(uri: str, bios: dict) -> str:
            ...
    """
    def decorator(fn: ResourceFn) -> ResourceFn:
        metadata = ResourceMetadata(
            uri=str(uri),
            name=name,
            description=description,
            mime_type=mime_type,
            is_template=is_template,
        )
        resource_registry[str(uri)] = RegisteredResource(
            func=fn,
            metadata=metadata,
        )
        return fn

    return decorator


def get_all_resources() -> list[Resource]:
    """Genera la lista di Resource MCP statiche dal registry."""
    return [
        Resource(
            uri=reg.metadata.uri,
            name=reg.metadata.name,
            description=reg.metadata.description,
            mimeType=reg.metadata.mime_type,
        )
        for reg in resource_registry.values()
        if not reg.metadata.is_template
    ]


def get_all_resource_templates() -> list[ResourceTemplate]:
    """Genera la lista di ResourceTemplate MCP dal registry."""
    return [
        ResourceTemplate(
            uriTemplate=reg.metadata.uri,
            name=reg.metadata.name,
            description=reg.metadata.description,
            mimeType=reg.metadata.mime_type,
        )
        for reg in resource_registry.values()
        if reg.metadata.is_template
    ]


async def read_resource_from_registry(
    uri: str,
    biographies: BiographiesDict,
) -> str:
    """
    Legge una resource dal registry con dispatch automatico.
    Prima cerca match esatto (risorse statiche), poi match per prefisso (template).
    """
    uri_str = str(uri)

    # 1. Match esatto (risorse statiche)
    if uri_str in resource_registry:
        reg = resource_registry[uri_str]
        if not reg.metadata.is_template:
            return await reg.func(biographies)

    # 2. Match per prefisso (template resources)
    for reg_uri, reg in resource_registry.items():
        if reg.metadata.is_template:
            # Estrai il prefisso dal template (tutto prima di '{')
            prefix = reg_uri.split("{")[0]
            if uri_str.startswith(prefix):
                return await reg.func(uri_str, biographies)

    return f"Resource '{uri_str}' not found"
