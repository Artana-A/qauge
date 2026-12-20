import asyncio
from contextlib import asynccontextmanager
from types import SimpleNamespace
from unittest.mock import AsyncMock, Mock

from ollama import ResponseError
import pytest

from ai.assistant import QuantLensAssistant, recent_history
from ai.llm_client import QuantLensLLMClient


def test_cpu_retry_only_for_cuda_initialization():
    llm = QuantLensLLMClient()
    failure = ResponseError("CUDA error: shared object initialization failed", 500)
    llm.client.chat = Mock(side_effect=[failure, "ok", ResponseError("missing model", 404)])
    assert llm.chat([]) == "ok"
    assert llm.client.chat.call_args.kwargs["options"]["num_gpu"] == 0
    with pytest.raises(ResponseError):
        llm.chat([])
    assert "num_gpu" not in llm.client.chat.call_args.kwargs["options"]


def test_follow_up_keeps_scope_after_long_conversation():
    trace = [{"result": {"status": "success", "ticker": "BBRI.JK", "period": "6mo"}}]
    history = [
        {"role": "user", "content": "Analisis BBRI selama 6 bulan"},
        {"role": "assistant", "content": "hasil", "tool_trace": trace},
    ]
    for _ in range(10):
        history.extend([
            {"role": "user", "content": "Jelaskan lebih lanjut"},
            {"role": "assistant", "content": "x" * 500},
        ])
    messages = recent_history(history)
    assert "BBRI.JK" in messages[0]["content"]
    assert "6mo" in messages[0]["content"]
    assert sum(len(m["content"]) for m in messages[1:]) <= 2400
    assert messages[1]["role"] == "user"


def test_model_failure_keeps_completed_tool_results():
    assistant = QuantLensAssistant()
    session = AsyncMock()
    tool = SimpleNamespace(name="get_stock_price", description="", inputSchema={})
    session.list_tools.return_value = [tool]
    session.call_tool.return_value = {"status": "success", "ticker": "BBCA.JK"}

    @asynccontextmanager
    async def connect():
        yield session

    assistant.mcp.session = Mock(side_effect=connect)
    function = SimpleNamespace(name=tool.name, arguments={"ticker": "BBCA"})
    message = Mock(tool_calls=[SimpleNamespace(function=function)])
    assistant.llm.chat = Mock(side_effect=[SimpleNamespace(message=message), TimeoutError()])
    answer = asyncio.run(assistant.ask("Harga BBCA?"))
    assert "Ollama" in answer
    assert assistant.tool_trace[0]["result"]["ticker"] == "BBCA.JK"
    assistant.mcp.session.assert_called_once()
    session.list_tools.assert_awaited_once()
    session.call_tool.assert_awaited_once()


def test_mcp_failure_is_reported_separately():
    assistant = QuantLensAssistant()
    assistant.mcp.session = Mock(side_effect=ConnectionError())
    answer = asyncio.run(assistant.ask("Harga BBCA?"))
    assert "MCP" in answer
    assert "Ollama" not in answer
