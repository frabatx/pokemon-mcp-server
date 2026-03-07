from .register import register_resource, ResourceNames, BiographiesDict


@register_resource(
    uri=ResourceNames.POKEMON_LIST,
    name="Pokemon List",
    description="Complete list of all 809 available Pokemon names",
)
async def pokemon_list(bios: BiographiesDict) -> str:
    """Ritorna la lista ordinata di tutti i Pokemon disponibili."""
    names = sorted([bio["name"] for bio in bios.values()])
    return "\n".join(names)
