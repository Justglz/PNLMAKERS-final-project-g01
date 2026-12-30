"""Check that the prices always have the same format, whatever the source."""

import pandas as pd

from src.data.source import SourceError

PRICE_COLUMNS = ["open", "high", "low", "close"]
COLUMNS = [*PRICE_COLUMNS, "volume"]


def validate(frame: pd.DataFrame) -> pd.DataFrame:
    """Return the prices if they are correct, otherwise raise SourceError."""
    if frame.empty:
        raise SourceError("no prices")
    if list(frame.columns) != COLUMNS:
        raise SourceError(f"wrong columns: {list(frame.columns)}")
    if not all(pd.api.types.is_numeric_dtype(dtype) for dtype in frame.dtypes):
        raise SourceError("some values are not numbers")

    index = frame.index
    if not isinstance(index, pd.DatetimeIndex) or index.tz is not None or index.name != "date":
        raise SourceError("the index must contain dates without a time zone")
    if not index.is_monotonic_increasing or not index.is_unique:
        raise SourceError("the dates must be sorted, without duplicates")

    if frame.isna().any(axis=None):
        raise SourceError("some values are missing")
    if (frame[PRICE_COLUMNS] <= 0).any(axis=None):
        raise SourceError("some prices are not positive")
    return frame
