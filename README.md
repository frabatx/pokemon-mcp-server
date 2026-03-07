# Pokemon MCP Servers

A collection of **Model Context Protocol (MCP)** servers for accessing Pokemon data through AI assistants like Claude Desktop, Cursor, and other MCP clients.

## Quick Start

### Prerequisites

- **Python 3.12+** with [uv](https://docs.astral.sh/uv/)
- **Docker Desktop** (for Evolutions Server / Neo4j)
- **Node.js** (for MCP Inspector)

### Setup

```bash
git clone https://github.com/frabatx/pokemon-mcp-servers.git
cd pokemon-mcp-servers

# Run any server
cd servers/biography-server
uv sync
uv run main.py
# -> [READY] Server listening on stdio

# Test with MCP Inspector
npx @modelcontextprotocol/inspector uv run main.py
# Open http://localhost:5173
```

### Neo4j Setup (Evolutions Server)

```bash
./setup.sh          # macOS/Linux
.\setup.ps1         # Windows PowerShell
```

## Available Servers

| Server | Tools | Resources | Prompts | Data Source |
|--------|:-----:|:---------:|:-------:|-------------|
| **Biography** | 4 | 2 | 3 | `biographies.json` (809 Pokemon) |
| **Statistics** | 16 | 4 | 3 | `statistics.csv` (41 columns) |
| **Evolutions** | 2 | — | — | Neo4j graph database |

## Project Structure

```
pokemon-mcp-servers/
├── servers/
│   ├── biography-server/       # Biografie e ricerca testuale
│   ├── statistics-server/      # Stats, tipi, confronti, team building
│   └── evolutions-server/      # Catene evolutive (Neo4j)
├── data/                       # Dataset condivisi
│   ├── biographies.json
│   ├── statistics.csv
│   └── pokemon.cypher
├── tests/
│   ├── run_tests.py            # Integration test runner
│   └── config.yaml             # Test configuration
├── docs/
│   ├── registry-pattern.md     # Registry pattern deep dive
│   └── new-server-guide.md     # Guida creazione nuovo server
├── docker-compose.yml          # Neo4j infrastructure
└── setup.sh / setup.ps1        # One-command Neo4j setup
```

Each server follows a standardized layout:

```
my-server/
├── main.py              # Entry point
├── src/
│   ├── tools/
│   │   ├── __init__.py  # Auto-registration imports
│   │   ├── register.py  # Registry pattern
│   │   └── *.py         # Tool implementations (1 file = 1 tool)
│   └── utils/
│       └── load_data.py
└── pyproject.toml
```

## Registry Pattern

Adding a new tool = creating **1 file**. No changes needed in `main.py`.

Tools self-register via decorator, are auto-imported in `__init__.py`, and dispatched through a central registry. The server entry point stays at ~20 lines regardless of tool count.

See [docs/registry-pattern.md](docs/registry-pattern.md) for the full deep dive.

## Tools Reference

### Biography Server

| Tool | Description |
|------|-------------|
| `search_biography` | Search Pokemon biography by name |
| `search_biography_fulltext` | Full-text search across all biographies |
| `get_random_biography` | Get a random Pokemon biography |
| `list_all_pokemon` | List all available Pokemon |

### Statistics Server

| Tool | Description |
|------|-------------|
| `get_pokemon_stats` | Complete stats for a Pokemon |
| `calculate_type_effectiveness` | Type effectiveness multipliers |
| `get_resistances_and_weaknesses` | Type resistances and weaknesses |
| `find_pokemon_resistant_to_types` | Find Pokemon resistant to given types |
| `filter_pokemon_multi_criteria` | Filter by multiple criteria |
| `get_pokemon_by_stat_range` | Find Pokemon within a stat range |
| `get_pokemon_by_type_combination` | Find Pokemon by type1/type2 combo |
| `get_pokemon_by_ability` | Find Pokemon by ability |
| `get_pokemon_by_generation` | List Pokemon by generation |
| `compare_pokemon_head_to_head` | Compare two Pokemon stats |
| `find_similar_pokemon` | Find statistically similar Pokemon |
| `get_top_pokemon_by_stat` | Top N Pokemon by a specific stat |
| `get_extreme_pokemon` | Pokemon with highest/lowest stats |
| `calculate_stat_percentile` | Stat percentile ranking |
| `aggregate_stats_by_type` | Aggregate statistics by type |
| `calculate_bst_distribution` | Base Stat Total distribution analysis |

### Evolutions Server

| Tool | Description |
|------|-------------|
| `get_pokemon_types` | Get type information from graph |
| `get_pokemon_evolutions` | Get evolution chain from graph |

## Resources

Resources provide static data that AI assistants can read for context.

| Server | URI | Description |
|--------|-----|-------------|
| Biography | `pokemon://biography/list` | Complete list of all 809 Pokemon names |
| Biography | `pokemon://biography/{name}` | Biography of a specific Pokemon (template) |
| Statistics | `pokemon://stats/types` | All 18 Pokemon types |
| Statistics | `pokemon://stats/generations` | Generations with Pokedex ranges and counts |
| Statistics | `pokemon://stats/type-chart` | Type effectiveness chart |
| Statistics | `pokemon://stats/schema` | Dataset schema with column definitions |

## Prompts

Pre-configured workflows that guide the AI through multi-step tasks.

| Server | Prompt | Description |
|--------|--------|-------------|
| Biography | `pokemon-quiz` | Interactive quiz: guess the Pokemon from biography |
| Biography | `pokemon-comparison` | Detailed comparison between two Pokemon |
| Biography | `evolution-story` | Narrative story about a Pokemon's evolution |
| Statistics | `build-team` | Build a competitive team of 6 with balanced coverage |
| Statistics | `type-matchup-analysis` | Analyze type matchups and coverage gaps |
| Statistics | `counter-finder` | Find best counters for opponent Pokemon |

## Testing

Integration tests use the MCP SDK client to connect to each server via stdio and verify tools, resources, and prompts.

```bash
cd tests/
uv sync
uv run run_tests.py                    # Test all servers
uv run run_tests.py --server biography # Test a single server
uv run run_tests.py --quick            # 1 test per type (fast check)
```

Test cases are defined in `tests/config.yaml`. The evolutions server is disabled by default (requires Neo4j).

## Client Configuration

### Claude Desktop

Add to `~/Library/Application Support/Claude/claude_desktop_config.json` (macOS) or `%APPDATA%\Claude\claude_desktop_config.json` (Windows):

```json
{
  "mcpServers": {
    "pokemon-biography": {
      "command": "uv",
      "args": ["run", "main.py"],
      "cwd": "/absolute/path/to/pokemon-mcp-servers/servers/biography-server"
    },
    "pokemon-statistics": {
      "command": "uv",
      "args": ["run", "main.py"],
      "cwd": "/absolute/path/to/pokemon-mcp-servers/servers/statistics-server"
    },
    "pokemon-evolutions": {
      "command": "uv",
      "args": ["run", "main.py"],
      "cwd": "/absolute/path/to/pokemon-mcp-servers/servers/evolutions-server",
      "env": {
        "NEO4J_URI": "bolt://localhost:7687",
        "NEO4J_USER": "neo4j",
        "NEO4J_PASSWORD": "your_password"
      }
    }
  }
}
```

### Cursor

Add to `.cursor/mcp.json` in your project root:

```json
{
  "mcpServers": {
    "pokemon-biography": {
      "command": "uv",
      "args": ["run", "main.py"],
      "cwd": "/absolute/path/to/pokemon-mcp-servers/servers/biography-server"
    }
  }
}
```

## Creating a New Server

See [docs/new-server-guide.md](docs/new-server-guide.md) for the step-by-step guide.

## Troubleshooting

| Problem | Solution |
|---------|----------|
| Tool not registered | Check import in `src/tools/__init__.py` |
| `get_all_tools()` returns empty | Import tools AFTER importing `register.py` |
| Module not found | Run `uv sync` |
| Inspector can't connect | All prints must go to `stderr`, not `stdout` |

## Links

- [MCP Documentation](https://modelcontextprotocol.io/)
- [Python MCP SDK](https://github.com/modelcontextprotocol/python-sdk)
- [MCP Inspector](https://github.com/modelcontextprotocol/inspector)

## License

MIT License - see [LICENSE](LICENSE) for details.

## Author

**Francesco Battista** - [@frabatx](https://github.com/frabatx)
