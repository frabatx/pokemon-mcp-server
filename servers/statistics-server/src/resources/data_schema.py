import pandas as pd
from .register import register_resource, ResourceNames


@register_resource(
    uri=ResourceNames.DATA_SCHEMA,
    name="Data Schema",
    description="All available columns in the statistics dataset with their types",
    mime_type="text/markdown",
)
async def data_schema(df: pd.DataFrame) -> str:
    """Ritorna lo schema completo del dataset statistiche."""
    lines = ["# Statistics Dataset Schema\n"]
    lines.append(f"Total Pokemon: {len(df)}")
    lines.append(f"Total columns: {len(df.columns)}\n")
    for col in df.columns:
        dtype = str(df[col].dtype)
        non_null = df[col].notna().sum()
        lines.append(f"- `{col}` ({dtype}) - {non_null} non-null values")
    return "\n".join(lines)
