"""Daily returns, base 100 and performance over a period.

Returns are in decimal: 0.01 means +1 %. The prices are daily closes, aligned first with
align() from market.py, so they have no missing value.
"""

import pandas as pd

Prices = pd.Series | pd.DataFrame


def simple_returns(close: Prices) -> Prices:
    """Daily simple returns: r_t = P_t / P_(t-1) - 1.

    The first date has no previous price, so it is not in the result.
    Works on a Series or on a DataFrame (one column per ticker).
    A series of 0 or 1 day gives an empty result.
    """
    return (close / close.shift(1) - 1).iloc[1:]


def rebase(close: Prices, base: float = 100.0) -> Prices:
    """Start each series at the same level: value_t = base * P_t / P_0.

    The first value is exactly base. Works on a Series or on a DataFrame.
    Raise ValueError if there is no price.
    """
    if len(close) == 0:
        raise ValueError("no prices")
    return close / close.iloc[0] * base


def cumulative_return(close: pd.Series) -> float:
    """Performance over the whole period: P_last / P_first - 1, in decimal.

    One single price gives 0. Raise ValueError if there is no price.
    """
    if close.empty:
        raise ValueError("no prices")
    return float(close.iloc[-1] / close.iloc[0] - 1)


def relative_performance(asset_close: pd.Series, bench_close: pd.Series) -> pd.Series:
    """Cumulated performance of the stock minus the one of the index, for each date.

    Value on day t: (A_t / A_0 - 1) - (B_t / B_0 - 1), in decimal.
    0.05 means the stock did 5 percentage points better than the index since the start.
    The two series must be aligned (same dates). Raise ValueError otherwise, or if empty.
    """
    if asset_close.empty:
        raise ValueError("no prices")
    if not asset_close.index.equals(bench_close.index):
        raise ValueError("the series are not aligned, use align() first")
    asset = asset_close / asset_close.iloc[0] - 1
    bench = bench_close / bench_close.iloc[0] - 1
    return asset - bench
