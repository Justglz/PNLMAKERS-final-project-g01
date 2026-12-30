from datetime import UTC, datetime

import numpy as np
import pandas as pd
import pytest

from src.app import view
from src.data.service import PriceResult
from src.data.source import SourceError


class FakeMarket:
    """Replace get_prices. Each test can break, age or shorten a ticker."""

    def __init__(self):
        self.down = set()
        self.stale = set()
        self.frames = {
            ticker: invented_prices(seed) for seed, ticker in enumerate(["TTWO", "SONY", "^NDX"])
        }

    def get_prices(self, ticker, start, end):
        if ticker in self.down:
            raise SourceError("source down")
        fetched_at = datetime(2026, 12, 30, 9, 30, tzinfo=UTC)
        return PriceResult(self.frames[ticker], "Fake", fetched_at, ticker in self.stale)


def invented_prices(seed):
    dates = pd.bdate_range("2024-09-02", "2026-12-30", name="date")
    moves = np.random.default_rng(seed).normal(0, 0.01, len(dates))
    return pd.DataFrame({"close": 100 * (1 + moves).cumprod()}, index=dates)


@pytest.fixture
def market(monkeypatch):
    fake = FakeMarket()
    monkeypatch.setattr(view, "get_prices", fake.get_prices)
    return fake
