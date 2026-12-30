"""Put several price series on the same dates."""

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
