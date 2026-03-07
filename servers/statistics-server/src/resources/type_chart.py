import pandas as pd
from .register import register_resource, ResourceNames

# Tabella efficacia tipi completa
TYPE_CHART = {
    "Normal":   {"weak": ["Fighting"], "immune": ["Ghost"], "resist": []},
    "Fire":     {"weak": ["Water", "Ground", "Rock"], "immune": [], "resist": ["Fire", "Grass", "Ice", "Bug", "Steel", "Fairy"]},
    "Water":    {"weak": ["Electric", "Grass"], "immune": [], "resist": ["Fire", "Water", "Ice", "Steel"]},
    "Electric": {"weak": ["Ground"], "immune": [], "resist": ["Electric", "Flying", "Steel"]},
    "Grass":    {"weak": ["Fire", "Ice", "Poison", "Flying", "Bug"], "immune": [], "resist": ["Water", "Electric", "Grass", "Ground"]},
    "Ice":      {"weak": ["Fire", "Fighting", "Rock", "Steel"], "immune": [], "resist": ["Ice"]},
    "Fighting": {"weak": ["Flying", "Psychic", "Fairy"], "immune": [], "resist": ["Bug", "Rock", "Dark"]},
    "Poison":   {"weak": ["Ground", "Psychic"], "immune": [], "resist": ["Grass", "Fighting", "Poison", "Bug", "Fairy"]},
    "Ground":   {"weak": ["Water", "Grass", "Ice"], "immune": ["Electric"], "resist": ["Poison", "Rock"]},
    "Flying":   {"weak": ["Electric", "Ice", "Rock"], "immune": ["Ground"], "resist": ["Grass", "Fighting", "Bug"]},
    "Psychic":  {"weak": ["Bug", "Ghost", "Dark"], "immune": [], "resist": ["Fighting", "Psychic"]},
    "Bug":      {"weak": ["Fire", "Flying", "Rock"], "immune": [], "resist": ["Grass", "Fighting", "Ground"]},
    "Rock":     {"weak": ["Water", "Grass", "Fighting", "Ground", "Steel"], "immune": [], "resist": ["Normal", "Fire", "Poison", "Flying"]},
    "Ghost":    {"weak": ["Ghost", "Dark"], "immune": ["Normal", "Fighting"], "resist": ["Poison", "Bug"]},
    "Dragon":   {"weak": ["Ice", "Dragon", "Fairy"], "immune": [], "resist": ["Fire", "Water", "Electric", "Grass"]},
    "Dark":     {"weak": ["Fighting", "Bug", "Fairy"], "immune": ["Psychic"], "resist": ["Ghost", "Dark"]},
    "Steel":    {"weak": ["Fire", "Fighting", "Ground"], "immune": ["Poison"], "resist": ["Normal", "Grass", "Ice", "Flying", "Psychic", "Bug", "Rock", "Dragon", "Steel", "Fairy"]},
    "Fairy":    {"weak": ["Poison", "Steel"], "immune": ["Dragon"], "resist": ["Fighting", "Bug", "Dark"]},
}


@register_resource(
    uri=ResourceNames.TYPE_CHART,
    name="Type Effectiveness Chart",
    description="Complete type effectiveness chart: weaknesses, resistances, and immunities for all 18 types",
    mime_type="text/markdown",
)
async def type_chart(df: pd.DataFrame) -> str:
    """Ritorna la tabella completa di efficacia tipi."""
    lines = ["# Type Effectiveness Chart\n"]
    for type_name, info in sorted(TYPE_CHART.items()):
        lines.append(f"## {type_name}")
        lines.append(f"- **Weak to:** {', '.join(info['weak']) or 'None'}")
        lines.append(f"- **Resists:** {', '.join(info['resist']) or 'None'}")
        lines.append(f"- **Immune to:** {', '.join(info['immune']) or 'None'}")
        lines.append("")
    return "\n".join(lines)
