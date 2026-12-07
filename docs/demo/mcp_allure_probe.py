"""Real MCP client handshake with the allure-ci server from .mcp.json (stdio): initialize, list tools, call them.

Usage (repo root): uv run python docs/demo/mcp_allure_probe.py > docs/demo/mcp_allure_probe.txt
"""
import asyncio
import json
import os

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

cfg = json.load(open(".mcp.json"))["mcpServers"]["allure-ci"]
# Same expansion as Claude Code: "${VAR:-}" -> value from the environment or empty.
env = {k: os.environ.get(v[2:-1].split(":-")[0], "") for k, v in cfg.get("env", {}).items()}
params = StdioServerParameters(command=cfg["command"], args=cfg["args"], env={**os.environ, **env})


def show(result):
    text = "\n".join(c.text for c in result.content if getattr(c, "text", None))
    print(text[:1500])


async def main():
    print("$", cfg["command"], " ".join(cfg["args"]))
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        init = await session.initialize()
        print("server:", init.server_info.name, "| protocol:", init.protocol_version)
        tools = (await session.list_tools()).tools
        print("tools:", [t.name for t in tools])
        for name, args in [("run_tests", {"target": "tests/ui/test_cart.py"}),
                           ("allure_summary", {}),
                           ("failed_tests", {}),
                           ("test_result", {"name": "test_cart_badge_count"}),
                           ("jenkins_last_build", {"job": "saucedemo-autotests"})]:
            print(f"\n>>> tools/call {name} {json.dumps(args)}")
            show(await session.call_tool(name, args))


asyncio.run(main())
