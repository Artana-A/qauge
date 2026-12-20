import pandas as pd
import pytest

from mcp_server import server


@pytest.fixture
def history(monkeypatch):
    data = pd.DataFrame({
        "Open": 101, "High": 104, "Low": 99, "Volume": 1000,
        "Close": [None, 100, 102, 103, None],
    }, index=pd.date_range("2026-11-30", periods=5))
    monkeypatch.setattr(server, "get_stock_history", lambda ticker, period: data.iloc[::-1])
    return data


def test_dates_follow_valid_prices_across_tools(history):
    quote = server.get_stock_price("BBCA")
    assert quote["date"] == "2026-12-03"
    assert quote["close"] == 103
    indicators = server.get_stock_indicators("BBCA")
    assert indicators["date"] == quote["date"]
    assert indicators["indicators"]["Close"] == quote["close"]

    performance = server.get_stock_performance("BBCA", "6 bulan")
    risk = server.get_stock_risk("BBCA")
    comparison = server.compare_stocks("BBCA", "BMRI")["comparison"]
    for result in [performance, risk, *comparison.values()]:
        assert result["start_date"] == "2026-12-01"
        assert result["end_date"] == quote["date"]
    assert performance["performance"]["latest_price"] == 103
    assert performance["period"] == "6mo"


@pytest.mark.parametrize("column,value", [
    ("High", 101), ("Low", 0), ("Open", float("nan")), ("Volume", -1),
])
def test_invalid_daily_quote(history, column, value):
    history[column] = value
    assert server.get_stock_price("BBCA")["status"] == "error"


def test_duplicate_tickers():
    assert server.compare_stocks("bbca", "BBCA.JK")["status"] == "error"
