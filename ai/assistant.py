import asyncio
import json

from ai.llm_client import QuantLensLLMClient
from ai.prompts import SYSTEM_PROMPT

from mcp_client.client import QuantLensMCPClient


class QuantLensAssistant:
    """Main AI orchestration layer for QuantLens."""

    def __init__(self):

        self.llm = QuantLensLLMClient()
        self.mcp = QuantLensMCPClient()

        self.tools = []
        self.tool_trace = []

    async def initialize(self):
        """Discover MCP tools and convert their schemas."""

        mcp_tools = await self.mcp.list_tools()

        self.tools = [
            {
                "type": "function",
                "function": {
                    "name": tool.name,
                    "description": tool.description or "",
                    "parameters": tool.inputSchema
                }
            }
            for tool in mcp_tools
        ]

    async def ask(
        self,
        question: str,
        history: list | None = None
    ) -> str:

        self.tool_trace = []

        if not question.strip():
            return "Please enter a valid question."

        if not self.tools:
            await self.initialize()

        messages = [
            {
                "role": "system",
                "content": SYSTEM_PROMPT
            }
        ]

        if history:
            messages.extend(history)

        messages.append({
            "role": "user",
            "content": question
        })

        allowed_tools = {
            tool["function"]["name"]
            for tool in self.tools
        }

        max_iterations = 5

        for _ in range(max_iterations):

            response = await asyncio.to_thread(
                self.llm.chat,
                messages,
                self.tools
            )

            message = response.message

            messages.append(
                message.model_dump(exclude_none=True)
            )

            tool_calls = message.tool_calls

            if not tool_calls:

                return (
                    message.content
                    or "No response was generated."
                )

            for tool_call in tool_calls:

                tool_name = tool_call.function.name

                arguments = dict(
                    tool_call.function.arguments or {}
                )

                try:

                    if tool_name not in allowed_tools:
                        raise ValueError(
                            "Unknown or unauthorized tool."
                        )

                    result = await self.mcp.call_tool(
                        tool_name,
                        arguments
                    )

                except Exception as error:

                    result = {
                        "status": "error",
                        "message": str(error)
                    }

                self.tool_trace.append({
                    "tool": tool_name,
                    "arguments": arguments,
                    "result": result
                })

                messages.append({
                    "role": "tool",
                    "tool_name": tool_name,
                    "content": json.dumps(
                        result,
                        ensure_ascii=False,
                        default=str
                    )
                })

        return (
            "The analysis could not be completed "
            "within the allowed tool-calling limit."
        )


async def main():

    assistant = QuantLensAssistant()

    await assistant.initialize()

    print("\nQuantLens AI Assistant\n")

    print(f"Model: {assistant.llm.model}")
    print(f"Available tools: {len(assistant.tools)}")

    question = "Berapa harga saham BBCA terakhir?"

    print(f"\nUser: {question}")

    answer = await assistant.ask(question)

    print("\nMCP Tool Trace\n")

    print(json.dumps(
        assistant.tool_trace,
        indent=4,
        ensure_ascii=False,
        default=str
    ))

    print("\nAI Response\n")

    print(answer)


if __name__ == "__main__":
    asyncio.run(main())