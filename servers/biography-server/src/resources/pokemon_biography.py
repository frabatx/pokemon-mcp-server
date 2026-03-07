from .register import register_resource, ResourceNames, BiographiesDict


@register_resource(
    uri=ResourceNames.POKEMON_BIOGRAPHY,
    name="Pokemon Biography",
    description="Get the biography of a specific Pokemon by name",
    mime_type="text/markdown",
    is_template=True,
)
async def pokemon_biography(uri: str, bios: BiographiesDict) -> str:
    """Ritorna la biografia di un Pokemon specifico dall'URI template."""
    name = uri.replace("pokemon://biography/", "").lower()

    if name in bios:
        bio = bios[name]
        return f"# {bio['name']}\n\n{bio['bio']}"

    return f"Pokemon '{name}' not found."
