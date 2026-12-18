import pandas as pd


def calculate_sma(
    close: pd.Series,
    period: int = 20
) -> pd.Series:
    """Calculate Simple Moving Average."""

    return close.rolling(window=period).mean()


def calculate_ema(
    close: pd.Series,
    period: int = 20
) -> pd.Series:
    """Calculate Exponential Moving Average."""

    return close.ewm(
        span=period,
        adjust=False,
        min_periods=period
    ).mean()


def calculate_rsi(
    close: pd.Series,
    period: int = 14
) -> pd.Series:
    """Calculate Relative Strength Index using Wilder smoothing."""

    delta = close.diff()

    gain = delta.clip(lower=0)
    loss = -delta.clip(upper=0)

    avg_gain = gain.rolling(period).mean()
    avg_loss = loss.rolling(period).mean()

    for i in range(period + 1, len(close)):
        avg_gain.iloc[i] = (
            avg_gain.iloc[i - 1] * (period - 1)
            + gain.iloc[i]
        ) / period

        avg_loss.iloc[i] = (
            avg_loss.iloc[i - 1] * (period - 1)
            + loss.iloc[i]
        ) / period

    rs = avg_gain / avg_loss

    rsi = 100 - (100 / (1 + rs))

    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain > 0),
        100
    )

    rsi = rsi.mask(
        (avg_loss == 0) & (avg_gain == 0),
        50
    )

    return rsi


def calculate_macd(
    close: pd.Series,
    fast: int = 12,
    slow: int = 26,
    signal: int = 9
) -> pd.DataFrame:
    """Calculate MACD, signal line, and histogram."""

    fast_ema = calculate_ema(close, fast)
    slow_ema = calculate_ema(close, slow)

    macd = fast_ema - slow_ema

    signal_line = calculate_ema(macd, signal)

    histogram = macd - signal_line

    return pd.DataFrame({
        "MACD": macd,
        "MACD_Signal": signal_line,
        "MACD_Histogram": histogram
    })


def add_technical_indicators(
    data: pd.DataFrame
) -> pd.DataFrame:
    """Add technical indicators to stock price data."""

    required_columns = {"Close", "Volume"}

    if data.empty:
        raise ValueError("Stock data is empty.")

    if not required_columns.issubset(data.columns):
        raise ValueError("Required stock columns are missing.")

    result = data.copy().sort_index()

    close = result["Close"]

    result["SMA_20"] = calculate_sma(close, 20)
    result["SMA_50"] = calculate_sma(close, 50)

    result["EMA_20"] = calculate_ema(close, 20)

    result["RSI_14"] = calculate_rsi(close, 14)

    macd = calculate_macd(close)

    result = result.join(macd)

    result["Average_Volume_20"] = (
        result["Volume"].rolling(20).mean()
    )

    return result


def get_latest_indicators(
    data: pd.DataFrame
) -> dict:
    """Return the latest technical indicator values."""

    result = add_technical_indicators(data)

    latest = result.iloc[-1]

    columns = [
        "Close",
        "SMA_20",
        "SMA_50",
        "EMA_20",
        "RSI_14",
        "MACD",
        "MACD_Signal",
        "MACD_Histogram",
        "Average_Volume_20"
    ]

    return {
        column: (
            None
            if pd.isna(latest[column])
            else round(float(latest[column]), 2)
        )
        for column in columns
    }


if __name__ == "__main__":

    from core.market_data import get_stock_history

    data = get_stock_history("BBCA", period="6mo")

    indicators = get_latest_indicators(data)

    print("\nQuantLens Technical Indicators\n")

    for key, value in indicators.items():
        print(f"{key}: {value}")