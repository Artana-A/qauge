import asyncio
import json
import sys
from contextlib import asynccontextmanager
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


PROJECT_ROOT = Path(__file__).resolve().parents[1]


class QuantLensSession:
    def __init__(self, session: ClientSession):
        self.session = session

    async def list_tools(self) -> list:
        response = await self.session.list_tools()
        return response.tools

    async def call_tool(self, tool_name: str, arguments: dict):
        result = await self.session.call_tool(tool_name, arguments=arguments)
        if result.isError:
            raise RuntimeError(str(result.content))

        if result.structuredContent is not None:
            return result.structuredContent

        for item in result.content:
            if item.type == "text":
                try:
                    return json.loads(item.text)
                except json.JSONDecodeError:
                    return item.text

        raise RuntimeError("MCP returned no supported content.")


class QuantLensMCPClient:
    """Share one server within a question, including tool discovery."""

    def __init__(self):
        self.server_params = StdioServerParameters(
            command=sys.executable,
            args=["-m", "mcp_server.server"],
            cwd=str(PROJECT_ROOT)
        )

    @asynccontextmanager
    async def session(self):
        async with stdio_client(self.server_params) as (read, write):
            async with ClientSession(read, write) as session:
                await session.initialize()
                yield QuantLensSession(session)

    async def list_tools(self) -> list:
        async with self.session() as session:
            return await session.list_tools()

    async def call_tool(self, tool_name: str, arguments: dict):
        async with self.session() as session:
            return await session.call_tool(tool_name, arguments)


async def main():

    client = QuantLensMCPClient()

    print("\nQuantLens MCP Tool Discovery\n")

    tools = await client.list_tools()

    for tool in tools:
        print(f"- {tool.name}")

    print(f"\nTotal tools: {len(tools)}")

    print("\nQuantLens MCP Tool Calling\n")

    result = await client.call_tool(
        "get_stock_price",
        {"ticker": "BBCA"}
    )

    print(json.dumps(
        result,
        indent=4,
        ensure_ascii=False
    ))


if __name__ == "__main__":
    asyncio.run(main())
