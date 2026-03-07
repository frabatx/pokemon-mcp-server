import pandas as pd
from .register import register_resource, ResourceNames


@register_resource(
    uri=ResourceNames.POKEMON_TYPES,
    name="Pokemon Types",
    description="Complete list of all 18 Pokemon types",
)
async def pokemon_types(df: pd.DataFrame) -> str:
    """Ritorna la lista ordinata di tutti i tipi Pokemon."""
    types = sorted(df["type1"].unique().tolist())
    return "\n".join(types)
