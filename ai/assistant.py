import asyncio
import json

from ai.llm_client import QuantLensLLMClient
from ai.prompts import SYSTEM_PROMPT

from mcp_client.client import QuantLensMCPClient


def recent_history(history: list, character_limit: int = 2400) -> list:
    """Keep recent turns and the latest successful scope, even after trimming."""
    scope = None
    turns = []
    for message in reversed(history):
        if not scope:
            for item in reversed(message.get("tool_trace", [])):
                result = item.get("result")
                if not isinstance(result, dict) or result.get("status") != "success":
                    continue
                tickers = list(result.get("comparison", {}))
                if result.get("ticker"):
                    tickers = [result["ticker"]]
                if tickers:
                    scope = {"tickers": tickers, "period": result.get("period")}
                    break
        content = message["content"]
        character_limit -= len(content)
        if character_limit >= 0:
            turns.append({"role": message["role"], "content": content})
        elif scope:
            break

    if turns and turns[-1]["role"] == "assistant":
        turns.pop()
    messages = []
    if scope:
        messages.append({
            "role": "system",
            "content": "Last successful research scope for follow-ups: " + json.dumps(scope)
        })
    return messages + list(reversed(turns))


class QuantLensAssistant:
    """Main AI orchestration layer for QuantLens."""

    def __init__(self):

        self.llm = QuantLensLLMClient()
        self.mcp = QuantLensMCPClient()

        self.tools = []
        self.tool_trace = []

    async def initialize(self, session=None):
        """Discover MCP tools and convert their schemas."""

        client = session or self.mcp
        mcp_tools = await client.list_tools()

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
            return "Masukkan pertanyaan tentang saham."

        messages = recent_history(history or [])
        try:
            async with self.mcp.session() as session:
                if not self.tools:
                    await self.initialize(session)
                return await self._answer(question, messages, session)
        except Exception:
            return "Layanan data saham (MCP) gagal terhubung. Coba lagi."

    async def _answer(self, question, history, session):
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

            try:
                response = await asyncio.to_thread(
                    self.llm.chat,
                    messages,
                    self.tools
                )
            except Exception:
                return (
                    "Model gagal menyusun jawaban. Periksa layanan Ollama "
                    "dan pastikan model yang dipilih tersedia."
                )

            message = response.message

            messages.append(
                message.model_dump(exclude_none=True)
            )

            tool_calls = message.tool_calls

            if not tool_calls:

                return (
                    message.content
                    or "Model tidak memberikan jawaban. Coba lagi."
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

                    result = await session.call_tool(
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
            "Batas pengambilan data tercapai. Coba ajukan pertanyaan yang lebih spesifik."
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
