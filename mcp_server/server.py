
import math

from mcp.server.fastmcp import FastMCP

from core.market_data import (
    get_stock_history,
    normalize_ticker
)

from core.analytics import (
    get_price_summary,
    calculate_volatility,
    calculate_max_drawdown,
    valid_price_history
)

from core.indicators import get_latest_indicators


mcp = FastMCP("QuantLens")


VALID_PERIODS = {
    "1mo",
    "3mo",
    "6mo",
    "1y",
    "2y",
    "5y"
}


def validate_period(period: str) -> str:
    """Normalize and validate historical periods."""

    period = " ".join(period.strip().lower().split())

    aliases = {
        "1m": "1mo",
        "3m": "3mo",
        "6m": "6mo",

        "1 month": "1mo",
        "1 months": "1mo",
        "3 months": "3mo",
        "6 months": "6mo",

        "1 bulan": "1mo",
        "3 bulan": "3mo",
        "6 bulan": "6mo",

        "1 year": "1y",
        "2 years": "2y",
        "5 years": "5y",

        "1 tahun": "1y",
        "2 tahun": "2y",
        "5 tahun": "5y"
    }

    period = aliases.get(period, period)

    if period not in VALID_PERIODS:

        raise ValueError(
            "Invalid period. Use 1mo, 3mo, 6mo, "
            "1y, 2y, or 5y."
        )

    return period


def error_response(error: Exception) -> dict:
    """Return a structured error response."""

    return {
        "status": "error",
        "message": str(error)
    }


def load_history(ticker: str, period: str):
    return valid_price_history(get_stock_history(ticker, period=period))


@mcp.tool()
def get_stock_price(ticker: str) -> dict:
    """
    Get the latest available daily stock price
    for an Indonesian stock.

    ticker: Indonesian stock ticker, such as BBCA,
    BBRI, BMRI, or TLKM.

    Returns the latest available historical daily
    market data, not guaranteed real-time prices.
    """

    try:

        data = load_history(ticker, "1mo")
        latest = data.iloc[-1]
        prices = {
            key.lower(): float(latest[key])
            for key in ("Open", "High", "Low", "Close")
        }
        if not all(math.isfinite(value) and value > 0 for value in prices.values()):
            raise ValueError("Invalid daily prices.")
        if min(prices.values()) != prices["low"] or max(prices.values()) != prices["high"]:
            raise ValueError("Daily prices are outside the reported range.")
        volume = float(latest["Volume"])
        if not volume.is_integer() or volume < 0:
            raise ValueError("Invalid daily trading volume.")

        return {
            "status": "success",
            "ticker": normalize_ticker(ticker),
            "currency": "IDR",
            "date": data.index[-1].strftime(
                "%Y-%m-%d"
            ),
            **prices,
            "volume": int(volume),
            "source": "Yahoo Finance"
        }

    except Exception as error:

        return error_response(error)


@mcp.tool()
def get_stock_performance(
    ticker: str,
    period: str = "6mo"
) -> dict:
    """
    Analyze historical stock price performance,
    including daily and period returns.

    ticker: Indonesian stock ticker, such as BBCA.

    period: Use 1mo, 3mo, 6mo, 1y, 2y, or 5y.
    Use 6mo for six months.

    Daily return compares the latest close with
    the previous trading session.

    Period return compares the latest close with
    the first closing price in the selected period.
    """

    try:

        period = validate_period(period)

        data = load_history(ticker, period)

        return {
            "status": "success",
            "ticker": normalize_ticker(ticker),
            "period": period,
            "start_date": data.index[0].strftime(
                "%Y-%m-%d"
            ),
            "end_date": data.index[-1].strftime(
                "%Y-%m-%d"
            ),
            "currency": "IDR",
            "performance": get_price_summary(data),
            "source": "Yahoo Finance"
        }

    except Exception as error:

        return error_response(error)


@mcp.tool()
def get_stock_risk(
    ticker: str,
    period: str = "6mo"
) -> dict:
    """
    Calculate historical annualized volatility
    and maximum drawdown.

    ticker: Indonesian stock ticker, such as TLKM.

    period: Use 1mo, 3mo, 6mo, 1y, 2y, or 5y.
    Use 6mo for six months.

    Annualized volatility is calculated from
    historical daily price returns.

    Maximum drawdown measures the largest
    historical peak-to-trough price decline.
    """

    try:

        period = validate_period(period)

        data = load_history(ticker, period)

        return {
            "status": "success",
            "ticker": normalize_ticker(ticker),
            "period": period,
            "start_date": data.index[0].strftime(
                "%Y-%m-%d"
            ),
            "end_date": data.index[-1].strftime(
                "%Y-%m-%d"
            ),
            "annualized_volatility_pct":
                calculate_volatility(data),
            "maximum_drawdown_pct":
                calculate_max_drawdown(data),
            "source": "Yahoo Finance"
        }

    except Exception as error:

        return error_response(error)


@mcp.tool()
def get_stock_indicators(
    ticker: str,
    period: str = "6mo"
) -> dict:
    """
    Calculate technical indicators including
    SMA 20, SMA 50, EMA 20, RSI 14, MACD,
    and average trading volume.

    ticker: Indonesian stock ticker, such as BBCA.

    period: Use 1mo, 3mo, 6mo, 1y, 2y, or 5y.
    Prefer at least 6mo when calculating
    all technical indicators.

    Indicators may be null when historical
    data is insufficient.
    """

    try:

        period = validate_period(period)

        data = load_history(ticker, period)

        return {
            "status": "success",
            "ticker": normalize_ticker(ticker),
            "period": period,
            "date": data.index[-1].strftime(
                "%Y-%m-%d"
            ),
            "indicators": get_latest_indicators(data),
            "source": "Yahoo Finance"
        }

    except Exception as error:

        return error_response(error)


@mcp.tool()
def compare_stocks(
    ticker1: str,
    ticker2: str,
    period: str = "6mo"
) -> dict:
    """
    Compare historical performance, risk,
    and technical indicators of two
    Indonesian stocks.

    ticker1: First Indonesian stock ticker.

    ticker2: Second Indonesian stock ticker.

    period: Use 1mo, 3mo, 6mo, 1y, 2y, or 5y.
    Use 6mo for six months.

    Compare stocks using returns, historical
    risk metrics, and relevant indicators.

    Absolute share prices alone do not indicate
    which company has better performance.
    """

    try:

        period = validate_period(period)

        symbol1 = normalize_ticker(ticker1)
        symbol2 = normalize_ticker(ticker2)

        if symbol1 == symbol2:

            raise ValueError(
                "Please provide two different stocks."
            )

        results = {}

        for ticker in [ticker1, ticker2]:

            symbol = normalize_ticker(ticker)

            data = load_history(ticker, period)

            results[symbol] = {
                "start_date": data.index[0].strftime(
                    "%Y-%m-%d"
                ),
                "end_date": data.index[-1].strftime(
                    "%Y-%m-%d"
                ),
                "performance":
                    get_price_summary(data),
                "annualized_volatility_pct":
                    calculate_volatility(data),
                "maximum_drawdown_pct":
                    calculate_max_drawdown(data),
                "technical_indicators":
                    get_latest_indicators(data)
            }

        return {
            "status": "success",
            "period": period,
            "currency": "IDR",
            "comparison": results,
            "source": "Yahoo Finance"
        }

    except Exception as error:

        return error_response(error)


if __name__ == "__main__":

    mcp.run(transport="stdio")
