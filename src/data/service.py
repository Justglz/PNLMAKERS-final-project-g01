"""The only entry point to get prices. The other layers must not call the sources directly."""

import logging
from dataclasses import dataclass
from datetime import UTC, date, datetime

import pandas as pd

from src import config
from src.data import cache
from src.data.source import PriceSource, SourceError
from src.data.yahoo import YahooSource

logger = logging.getLogger(__name__)

# Tried in this order.
SOURCES: list[PriceSource] = [YahooSource()]


@dataclass(frozen=True)
class PriceResult:
    frame: pd.DataFrame  # index "date"; columns open, high, low, close, volume
    source: str
    fetched_at: datetime  # in UTC
    is_stale: bool  # True if the sources failed and these are old prices


def get_prices(ticker: str, start: date, end: date) -> PriceResult:
    """Return the daily prices from start to end, both included.

    Order: recent cache, then the sources, then old cache.
    Raise SourceError if there is no price at all.
    """
    if start > end:
        raise ValueError("start must be before end")

    saved = cache.read(ticker)
    if saved and saved.covers(start, end) and _is_recent(saved):
        return _result(saved, start, end, is_stale=False)

    fresh = _fetch(ticker, start, end, saved)
    if fresh:
        cache.write(ticker, fresh)
        return _result(fresh, start, end, is_stale=False)

    if saved:
        logger.warning("Old prices used for %s", ticker)
        return _result(saved, start, end, is_stale=True)
    raise SourceError(f"no prices available for {ticker}")


def _fetch(
    ticker: str, start: date, end: date, saved: cache.CacheEntry | None
) -> cache.CacheEntry | None:
    """Ask each source in turn. Return None if they all fail."""
    # Keep the period already saved, so a short request does not erase a long history.
    if saved:
        start = min(start, saved.start)
        end = max(end, saved.end)

    for source in SOURCES:
        try:
            frame = source.history(ticker, start, end)
        except SourceError as error:
            logger.warning("%s failed for %s: %s", source.name, ticker, error)
        else:
            return cache.CacheEntry(frame, source.name, datetime.now(UTC), start, end)
    return None


def _is_recent(entry: cache.CacheEntry) -> bool:
    age = datetime.now(UTC) - entry.fetched_at
    return age.total_seconds() < config.CACHE_TTL_S


def _result(entry: cache.CacheEntry, start: date, end: date, is_stale: bool) -> PriceResult:
    frame = entry.frame.loc[pd.Timestamp(start) : pd.Timestamp(end)]
    if frame.empty:
        raise SourceError(f"no prices between {start} and {end}")
    return PriceResult(frame, entry.source, entry.fetched_at, is_stale)
