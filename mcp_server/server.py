from mcp.server.fastmcp import FastMCP

from core.market_data import (
    get_stock_history,
    normalize_ticker
)

from core.analytics import (
    get_price_summary,
    calculate_volatility,
    calculate_max_drawdown
)

from core.indicators import get_latest_indicators


mcp = FastMCP("QuantLens")

VALID_PERIODS = {
    "1mo", "3mo", "6mo",
    "1y", "2y", "5y"
}


def validate_period(period: str) -> str:
    """Validate the requested historical period."""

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


@mcp.tool()
def get_stock_price(ticker: str) -> dict:
    """
    Get the latest available daily stock price
    for an Indonesian stock.
    """

    try:
        data = get_stock_history(
            ticker,
            period="1mo"
        )

        latest = data.iloc[-1]

        return {
            "status": "success",
            "ticker": normalize_ticker(ticker),
            "currency": "IDR",
            "date": data.index[-1].strftime(
                "%Y-%m-%d"
            ),
            "open": float(latest["Open"]),
            "high": float(latest["High"]),
            "low": float(latest["Low"]),
            "close": float(latest["Close"]),
            "volume": int(latest["Volume"]),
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
    """

    try:
        validate_period(period)

        data = get_stock_history(
            ticker,
            period=period
        )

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
    """

    try:
        validate_period(period)

        data = get_stock_history(
            ticker,
            period=period
        )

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
    Calculate SMA, EMA, RSI, MACD,
    and average trading volume.
    """

    try:
        validate_period(period)

        data = get_stock_history(
            ticker,
            period=period
        )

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
    """

    try:
        validate_period(period)

        results = {}

        for ticker in [ticker1, ticker2]:

            symbol = normalize_ticker(ticker)

            data = get_stock_history(
                ticker,
                period=period
            )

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