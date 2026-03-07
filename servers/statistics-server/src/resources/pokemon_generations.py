import pandas as pd
from .register import register_resource, ResourceNames


@register_resource(
    uri=ResourceNames.POKEMON_GENERATIONS,
    name="Pokemon Generations",
    description="All generations with Pokedex number ranges and Pokemon count",
    mime_type="text/markdown",
)
async def pokemon_generations(df: pd.DataFrame) -> str:
    """Ritorna l'elenco delle generazioni con range e conteggio."""
    lines = ["# Pokemon Generations\n"]
    for gen in sorted(df["generation"].unique()):
        gen_df = df[df["generation"] == gen]
        min_dex = gen_df["pokedex_number"].min()
        max_dex = gen_df["pokedex_number"].max()
        count = len(gen_df)
        lines.append(f"- **Gen {gen}**: #{min_dex}-#{max_dex} ({count} Pokemon)")
    return "\n".join(lines)
