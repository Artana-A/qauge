import numpy as np
import pandas as pd


def get_price_summary(data: pd.DataFrame) -> dict:
    """Calculate basic stock price statistics."""

    if data.empty or "Close" not in data.columns:
        raise ValueError("Valid stock price data is required.")

    close = data["Close"].dropna()

    if len(close) < 2:
        raise ValueError("At least two trading days are required.")

    latest_price = float(close.iloc[-1])
    previous_price = float(close.iloc[-2])

    daily_return = (
        (latest_price / previous_price) - 1
    ) * 100

    period_return = (
        (latest_price / float(close.iloc[0])) - 1
    ) * 100

    return {
        "latest_price": round(latest_price, 2),
        "previous_price": round(previous_price, 2),
        "daily_return_pct": round(daily_return, 2),
        "period_return_pct": round(period_return, 2),
        "highest_close": round(float(close.max()), 2),
        "lowest_close": round(float(close.min()), 2),
        "average_close": round(float(close.mean()), 2),
        "trading_days": len(close),
    }


def calculate_volatility(data: pd.DataFrame) -> float:
    """Calculate annualized historical volatility."""

    returns = data["Close"].dropna().pct_change().dropna()

    if len(returns) < 2:
        raise ValueError("Insufficient data for volatility.")

    volatility = returns.std() * np.sqrt(252) * 100

    return round(float(volatility), 2)


def calculate_max_drawdown(data: pd.DataFrame) -> float:
    """Calculate maximum historical drawdown."""

    close = data["Close"].dropna()

    if close.empty:
        raise ValueError("Insufficient price data.")

    running_max = close.cummax()

    drawdown = (close / running_max) - 1

    return round(float(drawdown.min() * 100), 2)


if __name__ == "__main__":

    from core.market_data import get_stock_history

    data = get_stock_history("BBCA", period="6mo")

    print("\nQuantLens Financial Analytics\n")

    summary = get_price_summary(data)

    for key, value in summary.items():
        print(f"{key}: {value}")

    print(
        "Annualized volatility:",
        calculate_volatility(data),
        "%"
    )

    print(
        "Maximum drawdown:",
        calculate_max_drawdown(data),
        "%"
    )