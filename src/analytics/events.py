"""Events about GTA VI and the event study with the market model."""

from pathlib import Path

import pandas as pd

from src.analytics.market import beta

EVENTS_FILE = Path(__file__).with_name("events.csv")


def load_events(path: Path = EVENTS_FILE) -> pd.DataFrame:
    """Read the events, sorted by date: columns date, ticker, label, kind, source_url.

    The date is day 0, the first session where the market can react. For an announcement
    made after the close, it is the next trading day.
    """
    events = pd.read_csv(path, parse_dates=["date"])
    return events.sort_values("date").reset_index(drop=True)


def event_study(
    asset_returns: pd.Series,
    bench_returns: pd.Series,
    event_date,
    pre: int = 10,
    post: int = 20,
    estimation: int = 120,
) -> pd.DataFrame:
    """Abnormal returns of a stock around an event, with the market model.

    Market model: R_asset = alpha + beta x R_bench, estimated on the `estimation` sessions
    that end just before the event window. The window goes from `pre` sessions before
    day 0 to `post` sessions after.
    expected = alpha + beta x R_bench, abnormal = R_asset - expected, car = cumulated abnormal.

    The returns are daily simple returns in decimal, aligned on the same dates.
    If event_date is a closed day, day 0 is the next session.
    If the window is cut by the end of the data, only the available days are returned.

    Returns a DataFrame indexed by relative_day (-pre ... post),
    with the columns asset, expected, abnormal, car.
    Raise ValueError if the series are not aligned, if the event is after the last date,
    or if there is not enough history before the window.
    """
    if not asset_returns.index.equals(bench_returns.index):
        raise ValueError("the series are not aligned, use align() first")

    dates = asset_returns.index
    day_0 = dates.searchsorted(pd.Timestamp(event_date))
    if day_0 == len(dates):
        raise ValueError("the event is after the last date")

    window_start = day_0 - pre
    estimation_start = window_start - estimation
    if estimation_start < 0:
        raise ValueError(f"not enough history: {estimation} sessions are needed before the window")

    estimation_asset = asset_returns.iloc[estimation_start:window_start]
    estimation_bench = bench_returns.iloc[estimation_start:window_start]
    b = beta(estimation_asset, estimation_bench)
    a = estimation_asset.mean() - b * estimation_bench.mean()

    window_end = min(day_0 + post + 1, len(dates))
    asset = asset_returns.iloc[window_start:window_end]
    expected = a + b * bench_returns.iloc[window_start:window_end]
    abnormal = asset - expected

    study = pd.DataFrame(
        {"asset": asset, "expected": expected, "abnormal": abnormal, "car": abnormal.cumsum()}
    )
    study.index = pd.RangeIndex(-pre, -pre + len(study), name="relative_day")
    return study
