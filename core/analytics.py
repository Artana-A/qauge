
import numpy as np
import pandas as pd


def valid_price_history(data: pd.DataFrame) -> pd.DataFrame:
    """Keep prices, dates and other columns aligned for all consumers."""

    if data.empty or "Close" not in data.columns:

        raise ValueError(
            "Valid stock price data is required."
        )

    history = data.sort_index().copy()
    history["Close"] = pd.to_numeric(history["Close"], errors="coerce")
    history = history.dropna(subset=["Close"])
    close = history["Close"]

    if close.empty:

        raise ValueError(
            "No valid closing prices are available."
        )

    if not np.isfinite(close.to_numpy()).all():

        raise ValueError(
            "Closing prices contain invalid values."
        )

    if (close <= 0).any():

        raise ValueError(
            "Closing prices must be greater than zero."
        )

    return history


def get_valid_close(data: pd.DataFrame) -> pd.Series:
    return valid_price_history(data)["Close"]


def get_price_summary(data: pd.DataFrame) -> dict:
    """Calculate historical stock price statistics."""

    close = get_valid_close(data)

    if len(close) < 2:

        raise ValueError(
            "At least two trading days are required."
        )

    latest_price = float(close.iloc[-1])

    previous_trading_day_close = float(
        close.iloc[-2]
    )

    period_start_close = float(
        close.iloc[0]
    )

    daily_return = (
        (
            latest_price /
            previous_trading_day_close
        ) - 1
    ) * 100

    period_return = (
        (
            latest_price /
            period_start_close
        ) - 1
    ) * 100

    return {
        "latest_price":
            round(latest_price, 2),

        "previous_trading_day_close":
            round(previous_trading_day_close, 2),

        "period_start_close":
            round(period_start_close, 2),

        "daily_return_pct":
            round(daily_return, 2),

        "period_return_pct":
            round(period_return, 2),

        "highest_close":
            round(float(close.max()), 2),

        "lowest_close":
            round(float(close.min()), 2),

        "average_close":
            round(float(close.mean()), 2),

        "trading_days":
            len(close)
    }


def calculate_volatility(data: pd.DataFrame) -> float:
    """
    Calculate annualized historical volatility.

    Daily return standard deviation is scaled
    using the square root of 252 trading days.
    """

    close = get_valid_close(data)

    returns = close.pct_change(
        fill_method=None
    ).dropna()

    if len(returns) < 2:

        raise ValueError(
            "Insufficient data for volatility."
        )

    volatility = (
        returns.std() *
        np.sqrt(252) *
        100
    )

    return round(
        float(volatility),
        2
    )


def calculate_max_drawdown(data: pd.DataFrame) -> float:
    """
    Calculate maximum historical drawdown.

    Maximum drawdown measures the largest
    decline from a previous closing-price peak.
    """

    close = get_valid_close(data)

    running_max = close.cummax()

    drawdown = (
        close / running_max
    ) - 1

    maximum_drawdown = (
        float(drawdown.min()) * 100
    )

    return round(
        maximum_drawdown,
        2
    )


if __name__ == "__main__":

    from core.market_data import get_stock_history

    data = get_stock_history(
        "BBCA",
        period="6mo"
    )

    print(
        "\nQuantLens Financial Analytics\n"
    )

    summary = get_price_summary(data)

    for key, value in summary.items():

        print(f"{key}: {value}")

    print(
        "\nAnnualized volatility:",
        calculate_volatility(data),
        "%"
    )

    print(
        "Maximum drawdown:",
        calculate_max_drawdown(data),
        "%"
    )
