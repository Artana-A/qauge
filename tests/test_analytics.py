import pandas as pd
import pytest

from core.analytics import get_price_summary, calculate_max_drawdown
from core.indicators import get_latest_indicators


def test_daily_and_period_returns_use_different_bases():
    data = pd.DataFrame({"Close": [100, 120, 108]})
    summary = get_price_summary(data)
    assert summary["daily_return_pct"] == -10
    assert summary["period_return_pct"] == 8
    assert calculate_max_drawdown(data) == -10


@pytest.mark.parametrize("prices", [[None, None], [100, 0], [100, float("inf")]])
def test_unusable_history(prices):
    with pytest.raises(ValueError):
        get_price_summary(pd.DataFrame({"Close": prices}))


def test_short_history_has_only_available_indicators():
    indicators = get_latest_indicators(pd.DataFrame({
        "Close": range(1, 21), "Volume": 100
    }))
    assert indicators["SMA_20"] == 10.5
    assert indicators["RSI_14"] == 100
    assert indicators["SMA_50"] is None
    assert indicators["MACD"] is None
