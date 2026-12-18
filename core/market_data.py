import re
import yfinance as yf
import pandas as pd


def normalize_ticker(ticker: str) -> str:
    """Convert Indonesian stock ticker to Yahoo Finance format."""

    ticker = ticker.strip().upper()

    if ticker.endswith(".JK"):
        ticker = ticker[:-3]

    if not re.fullmatch(r"[A-Z]{4}", ticker):
        raise ValueError("Invalid Indonesian stock ticker.")

    return f"{ticker}.JK"


def get_stock_history(
    ticker: str,
    period: str = "1mo"
) -> pd.DataFrame:
    """Retrieve historical Indonesian stock data."""

    symbol = normalize_ticker(ticker)

    try:
        stock = yf.Ticker(symbol)

        data = stock.history(
            period=period,
            interval="1d",
            auto_adjust=False
        )

    except Exception as error:
        raise RuntimeError(
            f"Failed to retrieve data for {symbol}: {error}"
        ) from error

    if data.empty:
        raise ValueError(
            f"No historical data available for {symbol}."
        )

    return data


if __name__ == "__main__":
    try:
        data = get_stock_history("BBCA", "1mo")

        print("\n=== QuantLens Market Data ===\n")
        print(data.tail())

        print("\nTotal trading days:", len(data))
        print("Latest closing price:", data["Close"].iloc[-1])

    except Exception as error:
        print("Error:", error)