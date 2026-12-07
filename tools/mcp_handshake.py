"""CI smoke check: start the allure-ci MCP server from .mcp.json, initialize, list its tools."""
import asyncio
import json

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


async def main():
    cfg = json.load(open(".mcp.json"))["mcpServers"]["allure-ci"]
    params = StdioServerParameters(command=cfg["command"], args=cfg["args"])
    async with stdio_client(params) as (read, write), ClientSession(read, write) as session:
        init = await session.initialize()
        tools = [tool.name for tool in (await session.list_tools()).tools]
    print(f"{init.server_info.name}: {tools}")
    assert "allure_summary" in tools


if __name__ == "__main__":
    asyncio.run(main())
