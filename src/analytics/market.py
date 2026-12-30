"""Put several price series on the same dates and compare a stock with the index."""

import pandas as pd


def align(closes: dict[str, pd.Series]) -> pd.DataFrame:
    """Keep only the dates that every series has.

    closes: one Series of daily closing prices per ticker, indexed by date.
    Returns a DataFrame with one column per ticker, in the order of the dict, sorted by date.
    Rows with a missing value are removed too.

    The three series (TTWO, SONY, ^NDX) follow the New York calendar and are in dollars,
    so there is no time shift and no currency conversion. Limit: Sony ADR still depends on
    the yen rate, because the share itself trades in Tokyo.

    Raise ValueError if closes is empty or if the series have no date in common.
    """
    if not closes:
        raise ValueError("no price series given")
    frame = pd.concat(closes, axis=1, join="inner").dropna().sort_index()
    if frame.empty:
        raise ValueError("no common date between the series")
    return frame


def beta(asset_returns: pd.Series, bench_returns: pd.Series) -> float:
    """How much the stock moves when the index moves: cov(asset, bench) / var(bench).

    Uses daily returns of aligned series. A beta of 1.5 means the stock moves on average
    1.5 % when the index moves 1 %.
    Raise ValueError if the series are not aligned, have less than 2 returns,
    or if the index does not move at all.
    """
    if not asset_returns.index.equals(bench_returns.index):
        raise ValueError("the series are not aligned, use align() first")
    if len(asset_returns) < 2:
        raise ValueError("at least 2 returns are needed")
    variance = bench_returns.var(ddof=1)
    if variance < 1e-12:
        raise ValueError("the index does not move, the beta is not defined")
    return float(asset_returns.cov(bench_returns) / variance)
