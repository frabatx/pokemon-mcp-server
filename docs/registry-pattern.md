# Registry Pattern - Deep Dive

## The Problem: Traditional MCP Servers

**Without Registry Pattern**, each tool requires modifications in 3+ places:

```
PROBLEM: Duplication and Coupling

1. Define enum with tool name           <- main.py
2. Implement tool function              <- tools/my_tool.py
3. Add to list_tools()                  <- main.py (manual!)
4. Add case to call_tool()              <- main.py (manual!)
5. Keep name/metadata synchronized      <- Error-prone!

Result:
- Code duplication
- Easy to make errors
- Hard to maintain
- Doesn't scale well
```

## The Solution: Registry Pattern with Auto-Discovery

**With Registry Pattern**, each tool is **self-contained**:

```
SOLUTION: Single Source of Truth

1. Create tool file with decorator      <- tools/my_tool.py
2. Auto-import                          <- tools/__init__.py
3. DONE!

Result:
- Zero duplication
- Tools self-contained
- Easy to add tools
- Scales perfectly
```

## 3-Layer Architecture

```
+-----------------------------------------------------+
|  LAYER 1: Server Entry Point                        |
|  (main.py)                                          |
|                                                     |
|  @server.list_tools()                               |
|  async def list_tools():                            |
|      return get_all_tools()  <- From registry       |
|                                                     |
|  @server.call_tool()                                |
|  async def call_tool(name, args):                   |
|      return await call_tool_from_registry(...)      |
|                                                     |
|  ZERO business logic - Only delegation!             |
+------------------+----------------------------------+
                   |
                   | delegates to
                   |
+------------------v----------------------------------+
|  LAYER 2: Registry & Dispatcher                     |
|  (src/tools/register.py)                            |
|                                                     |
|  tool_registry = {}  <- Global dictionary           |
|                                                     |
|  @register_tool(name, description, schema)          |
|  def decorator(fn):                                 |
|      tool_registry[name] = RegisteredTool(...)      |
|      return fn                                      |
|                                                     |
|  get_all_tools() -> Generate Tool list              |
|  call_tool_from_registry() -> Dispatcher            |
|                                                     |
|  AUTO-DISCOVERY: Finds all registered tools         |
+------------------+----------------------------------+
                   |
                   | registers
                   |
+------------------v----------------------------------+
|  LAYER 3: Tool Implementations                      |
|  (src/tools/my_tool.py, etc.)                       |
|                                                     |
|  @register_tool(                                    |
|      name=ToolNames.MY_TOOL,                        |
|      description="...",                             |
|      input_schema={...}                             |
|  )                                                  |
|  async def my_tool(args, data):                     |
|      # ... specific logic ...                       |
|      return [TextContent(...)]                      |
|                                                     |
|  SELF-CONTAINED: Everything in one file!            |
+-----------------------------------------------------+
```

## Auto-Registration Flow

**What happens when the server starts:**

1. **Server Import** - Python executes: `python main.py`
2. **Server imports Tools Package** - `from src.tools.register import ...` triggers `src/tools/__init__.py`
3. **Tools Package imports each Tool**
   ```python
   # In src/tools/__init__.py:
   from . import my_first_tool
   from . import my_second_tool
   ```
4. **Each Import executes the Decorator**
   ```python
   @register_tool(...)  # DECORATOR EXECUTES NOW!
   async def my_first_tool(...): ...
   # -> tool_registry["my_first_tool"] = RegisteredTool(...)
   ```
5. **Registry Populated** - All tools discoverable via `tool_registry`
6. **Server Ready** - `get_all_tools()` and `call_tool_from_registry()` work automatically

## Registry Components

### 1. Type Aliases (Type Safety)

```python
# Python 3.12 type statement
type ToolArguments = dict[str, Any]
type ToolResult = list[TextContent]
type ToolFn = Callable[..., Awaitable[ToolResult]]
```

### 2. ToolNames Enum (Centralized Names)

```python
class ToolNames(StrEnum):
    MY_FIRST_TOOL = "my_first_tool"
    MY_SECOND_TOOL = "my_second_tool"
```

### 3. Metadata Dataclasses (Structure)

```python
@dataclass
class ToolMetadata:
    name: str
    description: str
    input_schema: dict[str, Any]

@dataclass
class RegisteredTool:
    func: ToolFn
    metadata: ToolMetadata
```

### 4. Decorator (Auto-Registration)

```python
def register_tool(name, description, input_schema):
    def decorator(fn):
        metadata = ToolMetadata(...)
        tool_registry[name] = RegisteredTool(func=fn, metadata=metadata)
        return fn
    return decorator
```

### 5. Utility Functions (Public API)

```python
def get_all_tools() -> list[Tool]:
    """Generate MCP Tool list from registry"""
    return [
        Tool(
            name=reg.metadata.name,
            description=reg.metadata.description,
            inputSchema=reg.metadata.input_schema
        )
        for reg in tool_registry.values()
    ]

async def call_tool_from_registry(name, args, data):
    """Intelligent dispatcher with introspection"""
    if name not in tool_registry:
        return error_response(...)

    func = tool_registry[name].func

    # Introspection: 1 or 2 parameters?
    sig = inspect.signature(func)
    params = list(sig.parameters.keys())

    if len(params) == 1:
        return await func(data)
    else:
        return await func(args, data)
```

## Pattern Comparison

| Aspect | Traditional | Registry Pattern |
|--------|-------------|------------------|
| **Adding tools** | Modify 4+ files | Create 1 file |
| **Synchronization** | Manual | Automatic |
| **Server main** | 100+ lines | 20 lines |
| **Duplication** | High | None |
| **Maintainability** | Difficult | Easy |
| **Scalability** | Limited | Unlimited |
| **Errors** | Frequent | Rare |

## Design Principles

1. **DRY** - Tool name in 1 place only, zero duplication
2. **Single Responsibility** - Server: orchestration, Registry: discovery/dispatch, Tools: business logic
3. **Open/Closed Principle** - Open for extension (new tools), closed for modification (server main unchanged)
4. **Scalability** - 10 or 100 tools = same 20-line server main

## Tool File Structure

```
src/tools/my_tool.py
|
|- 1. IMPORTS
|    TextContent, decorator, types, utilities
|
|- 2. DECORATOR @register_tool
|    name, description, input_schema
|
|- 3. ASYNC FUNCTION
     A. Input Validation
     B. Business Logic
     C. Error Handling
     D. Output Formatting (Markdown)
     E. Return [TextContent(...)]
```
