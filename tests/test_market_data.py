from unittest.mock import patch

import pandas as pd
import pytest

from core.market_data import get_stock_history, normalize_ticker


def test_ticker_normalization():
    assert normalize_ticker(" bbca.jk ") == "BBCA.JK"
    with pytest.raises(ValueError):
        normalize_ticker("BBCA.US")


@patch("core.market_data.yf.Ticker")
def test_empty_provider_response(ticker):
    ticker.return_value.history.return_value = pd.DataFrame()
    with pytest.raises(ValueError, match="BBCA.JK"):
        get_stock_history("BBCA")
