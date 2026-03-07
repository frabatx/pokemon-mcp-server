"""
Pokemon MCP Servers - Integration Test Runner

Usa il client MCP SDK per connettersi ai server via stdio
e testare Tools, Resources e Prompts.

Usage:
    cd tests/
    uv run run_tests.py                    # Testa tutto (da config.yaml)
    uv run run_tests.py --server biography # Testa solo un server
    uv run run_tests.py --quick            # Solo 1 test per tipo
"""

import asyncio
import argparse
import sys
from pathlib import Path

import yaml
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


# Colori output
GREEN = "\033[92m"
RED = "\033[91m"
YELLOW = "\033[93m"
CYAN = "\033[96m"
RESET = "\033[0m"
BOLD = "\033[1m"


def load_config(config_path: str = "config.yaml") -> dict:
    with open(Path(__file__).parent / config_path) as f:
        return yaml.safe_load(f)


async def test_server(server_name: str, server_config: dict, quick: bool = False):
    """Testa un singolo server: tools, resources, prompts."""
    server_path = Path(__file__).parent / server_config["path"]

    print(f"\n{BOLD}{CYAN}{'='*60}")
    print(f"  Testing: {server_name}")
    print(f"{'='*60}{RESET}\n")

    server_params = StdioServerParameters(
        command="uv",
        args=["run", "main.py"],
        cwd=str(server_path),
    )

    passed = 0
    failed = 0
    errors = []

    try:
        async with stdio_client(server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()

                # --- TOOLS ---
                tools_config = server_config.get("tools", [])
                if quick:
                    tools_config = tools_config[:1]

                if tools_config:
                    print(f"  {BOLD}TOOLS{RESET}")
                    for tc in tools_config:
                        try:
                            result = await session.call_tool(tc["name"], tc.get("args", {}))
                            text = result.content[0].text if result.content else "(empty)"
                            preview = text[:100].replace("\n", " ")
                            print(f"    {GREEN}PASS{RESET} {tc['name']} -> {preview}...")
                            passed += 1
                        except Exception as e:
                            print(f"    {RED}FAIL{RESET} {tc['name']} -> {e}")
                            errors.append(f"Tool {tc['name']}: {e}")
                            failed += 1

                # --- RESOURCES ---
                resources_config = server_config.get("resources", [])
                if quick:
                    resources_config = resources_config[:1]

                if resources_config:
                    print(f"\n  {BOLD}RESOURCES{RESET}")
                    for rc in resources_config:
                        try:
                            result = await session.read_resource(rc["uri"])
                            text = result.contents[0].text if result.contents else "(empty)"
                            preview = text[:100].replace("\n", " ")
                            print(f"    {GREEN}PASS{RESET} {rc['uri']} -> {preview}...")
                            passed += 1
                        except Exception as e:
                            print(f"    {RED}FAIL{RESET} {rc['uri']} -> {e}")
                            errors.append(f"Resource {rc['uri']}: {e}")
                            failed += 1

                # --- PROMPTS ---
                prompts_config = server_config.get("prompts", [])
                if quick:
                    prompts_config = prompts_config[:1]

                if prompts_config:
                    print(f"\n  {BOLD}PROMPTS{RESET}")
                    for pc in prompts_config:
                        try:
                            result = await session.get_prompt(pc["name"], pc.get("args", {}))
                            msg_count = len(result.messages)
                            desc = result.description or "(no description)"
                            print(f"    {GREEN}PASS{RESET} {pc['name']} -> {desc} ({msg_count} messages)")
                            passed += 1
                        except Exception as e:
                            print(f"    {RED}FAIL{RESET} {pc['name']} -> {e}")
                            errors.append(f"Prompt {pc['name']}: {e}")
                            failed += 1

    except Exception as e:
        print(f"  {RED}CONNECTION ERROR{RESET}: {e}")
        errors.append(f"Server connection: {e}")
        failed += 1

    # Summary
    print(f"\n  {BOLD}Result:{RESET} {GREEN}{passed} passed{RESET}", end="")
    if failed:
        print(f", {RED}{failed} failed{RESET}")
    else:
        print()

    return passed, failed, errors


async def main():
    parser = argparse.ArgumentParser(description="Pokemon MCP Servers Test Runner")
    parser.add_argument("--server", type=str, help="Test only this server (e.g. 'biography')")
    parser.add_argument("--quick", action="store_true", help="Run only 1 test per type")
    parser.add_argument("--config", type=str, default="config.yaml", help="Config file path")
    args = parser.parse_args()

    config = load_config(args.config)

    total_passed = 0
    total_failed = 0
    all_errors = []

    for server_name, server_config in config.items():
        if not server_config.get("enabled", True):
            print(f"\n{YELLOW}SKIP{RESET} {server_name} (disabled in config)")
            continue

        if args.server and args.server not in server_name:
            continue

        p, f, e = await test_server(server_name, server_config, quick=args.quick)
        total_passed += p
        total_failed += f
        all_errors.extend(e)

    # Final summary
    print(f"\n{BOLD}{'='*60}")
    print(f"  TOTAL: {GREEN}{total_passed} passed{RESET}", end="")
    if total_failed:
        print(f", {RED}{total_failed} failed{RESET}")
        print(f"\n  Errors:")
        for err in all_errors:
            print(f"    - {err}")
    else:
        print()
    print(f"{'='*60}{RESET}\n")

    sys.exit(1 if total_failed else 0)


if __name__ == "__main__":
    asyncio.run(main())
