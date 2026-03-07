# Guide: Creating a New Server

## Target Structure

```
my-server/
├── main.py                      # Entry point (standardized)
├── src/
│   ├── tools/
│   │   ├── __init__.py          # Package + auto-registration
│   │   ├── register.py          # Registry pattern
│   │   ├── my_first_tool.py     # Tool implementation
│   │   └── my_second_tool.py    # Tool implementation
│   └── utils/
│       ├── __init__.py
│       └── load_data.py         # Data loading/connection
├── pyproject.toml
├── .python-version
└── README.md
```

## Step 1: Initialize Project

```bash
cd servers/
uv init my-server
cd my-server
mkdir -p src/tools src/utils
touch src/__init__.py src/tools/__init__.py src/utils/__init__.py
```

## Step 2: pyproject.toml

```toml
[project]
name = "my-server"
version = "0.1.0"
description = "MCP Server for [your data]"
readme = "README.md"
requires-python = ">=3.12"
dependencies = [
    "mcp",
    # Add dependencies with: uv add <package>
]

[build-system]
requires = ["hatchling"]
build-backend = "hatchling.build"
```

## Step 3: Registry (src/tools/register.py)

Copy from any existing server and adapt:
1. Update **type aliases** for your data source
2. Populate **ToolNames** enum
3. Keep decorator, `get_all_tools()`, and `call_tool_from_registry()` as-is

## Step 4: Tool Implementation (src/tools/my_tool.py)

```python
from mcp.types import TextContent
from .register import register_tool, ToolNames, ToolArguments, ToolResult

@register_tool(
    name=ToolNames.MY_TOOL,
    description="Clear description for AI",
    input_schema={
        "type": "object",
        "properties": {
            "param1": {"type": "string", "description": "..."}
        },
        "required": ["param1"]
    }
)
async def my_tool(arguments: ToolArguments, data) -> ToolResult:
    param1 = arguments.get("param1", "")
    # ... business logic ...
    result = f"**Result:** {param1}"
    return [TextContent(type="text", text=result)]
```

## Step 5: Auto-Registration (src/tools/__init__.py)

```python
# Export registry components
from .register import tool_registry, ToolNames

# Import tools - auto-registration via decorator
from . import my_first_tool
from . import my_second_tool
```

**CRITICAL:** Tool imports MUST be after registry import!

## Step 6: Server Entry Point (main.py)

```python
import asyncio
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent / "src"))

from mcp.server import Server
from mcp.server.stdio import stdio_server
from mcp.types import Tool, TextContent

from tools.register import get_all_tools, call_tool_from_registry, tool_registry
from utils.load_data import DATA, DATA_PATH

server = Server("my-server-name")

@server.list_tools()
async def list_tools() -> list[Tool]:
    return get_all_tools()

@server.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    return await call_tool_from_registry(name, arguments, DATA)

async def async_main():
    print("[START] My Server", file=sys.stderr)
    print(f"[DATA] Loaded from: {DATA_PATH}", file=sys.stderr)
    print(f"[INFO] Registered tools: {list(tool_registry.keys())}", file=sys.stderr)
    print("[READY] Server listening on stdio\n", file=sys.stderr)

    async with stdio_server() as (read_stream, write_stream):
        await server.run(read_stream, write_stream, server.create_initialization_options())

def main():
    asyncio.run(async_main())

if __name__ == "__main__":
    main()
```

## Step 7: Test & Deploy

```bash
# Install dependencies
cd servers/my-server
uv sync

# Test registry
uv run python -c "from src.tools.register import tool_registry; print(list(tool_registry.keys()))"

# Test server
uv run main.py

# Test with MCP Inspector
npx @modelcontextprotocol/inspector uv run main.py
# Open http://localhost:5173
```

## Checklist

- [ ] `main.py` in server root
- [ ] `src/tools/register.py` with decorator + dispatcher
- [ ] `src/tools/__init__.py` with all tool imports
- [ ] At least 1 tool implemented with `@register_tool`
- [ ] `src/utils/` with data loading
- [ ] `pyproject.toml` with dependencies
- [ ] All prints to `stderr` (not stdout!)
- [ ] `uv sync` completes without errors
- [ ] `uv run main.py` starts without crashes
- [ ] Inspector connects and tools work

## Best Practices

**DO:**
- One tool = one file (snake_case matching tool name)
- Use `ToolNames` enum, never hardcode strings
- Format output in Markdown
- Handle errors gracefully with clear messages

**DON'T:**
- Modify `call_tool()` for each new tool
- Print to stdout (breaks MCP protocol)
- Forget tool import in `__init__.py`
- Mix business logic in server main
