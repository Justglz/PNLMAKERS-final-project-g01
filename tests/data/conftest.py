import pandas as pd
import pytest

from src import config


@pytest.fixture
def prices():
    """Invented prices for five trading days, from Monday 2 to Friday 6 November 2026."""
    dates = pd.date_range("2026-11-02", periods=5, name="date", unit="ns")
    close = [100.0, 102.0, 101.0, 105.0, 104.0]
    return pd.DataFrame(
        {
            "open": close,
            "high": [price + 1 for price in close],
            "low": [price - 1 for price in close],
            "close": close,
            "volume": [1000, 1100, 1200, 1300, 1400],
        },
        index=dates,
    )


@pytest.fixture(autouse=True)
def cache_dir(tmp_path, monkeypatch):
    """Each test has its own empty cache."""
    monkeypatch.setattr(config, "CACHE_DIR", tmp_path)
    return tmp_path
