"""What every price source must provide."""

from datetime import date
from typing import Protocol

import pandas as pd


class SourceError(Exception):
    """The prices are missing, incomplete or invalid."""


class PriceSource(Protocol):
    name: str

    def history(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        """Return the daily prices from start to end, both included."""
