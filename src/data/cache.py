"""Keep the downloaded prices on disk, with one Parquet file per ticker."""

import logging
import os
import re
from dataclasses import dataclass
from datetime import date, datetime
from pathlib import Path

import pandas as pd

from src import config
from src.data.schema import validate
from src.data.source import SourceError

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class CacheEntry:
    frame: pd.DataFrame
    source: str
    fetched_at: datetime
    start: date  # requested period, which can start or end on a closed day
    end: date

    def covers(self, start: date, end: date) -> bool:
        return self.start <= start and end <= self.end


def read(ticker: str) -> CacheEntry | None:
    """Return the saved prices, or None if there is no usable file."""
    path = _path(ticker)
    if not path.exists():
        return None
    try:
        frame = pd.read_parquet(path)
        details = frame.attrs
        frame.attrs = {}
        return CacheEntry(
            frame=validate(frame),
            source=details["source"],
            fetched_at=datetime.fromisoformat(details["fetched_at"]),
            start=date.fromisoformat(details["start"]),
            end=date.fromisoformat(details["end"]),
        )
    except (OSError, ValueError, KeyError, SourceError) as error:
        logger.warning("Cache file ignored for %s: %s", ticker, error)
        return None


def write(ticker: str, entry: CacheEntry) -> None:
    """Save the prices. An error here must not stop the dashboard."""
    path = _path(ticker)
    # Gunicorn has 2 workers. Each one writes its own file, then renames it in one step,
    # so nobody can read a file that is only half written.
    temporary = path.with_suffix(f".{os.getpid()}.tmp")
    frame = entry.frame.copy()
    frame.attrs = {
        "source": entry.source,
        "fetched_at": entry.fetched_at.isoformat(),
        "start": entry.start.isoformat(),
        "end": entry.end.isoformat(),
    }
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        frame.to_parquet(temporary)
        temporary.replace(path)
    except OSError as error:
        logger.warning("Prices not saved for %s: %s", ticker, error)


def _path(ticker: str) -> Path:
    """^NDX becomes _NDX.parquet, because some characters are not safe in a file name."""
    return config.CACHE_DIR / f"{re.sub(r'[^A-Za-z0-9.-]', '_', ticker)}.parquet"
