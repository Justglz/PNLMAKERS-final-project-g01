from datetime import date

import pandas as pd
import pytest

from src import config
from src.data import service
from src.data.source import SourceError

START, END = date(2026, 11, 2), date(2026, 11, 6)


class FakeSource:
    """A source that we can turn off. It remembers the periods we asked for."""

    name = "Fake"

    def __init__(self, prices):
        self.prices = prices
        self.works = True
        self.requests = []

    def history(self, ticker, start, end):
        self.requests.append((start, end))
        if not self.works:
            raise SourceError("source down")
        return self.prices.loc[str(start) : str(end)]


@pytest.fixture
def source(prices, monkeypatch):
    fake = FakeSource(prices)
    monkeypatch.setattr(service, "SOURCES", [fake])
    return fake


def test_first_call_uses_the_source(source, prices):
    result = service.get_prices("TTWO", START, END)

    pd.testing.assert_frame_equal(result.frame, prices, check_freq=False)
    assert result.source == "Fake"
    assert not result.is_stale


def test_second_call_uses_the_cache(source):
    first = service.get_prices("^NDX", START, END)
    second = service.get_prices("^NDX", START, END)

    pd.testing.assert_frame_equal(first.frame, second.frame, check_freq=False)
    assert second.fetched_at == first.fetched_at
    assert len(source.requests) == 1


def test_old_cache_is_updated(source, monkeypatch):
    service.get_prices("TTWO", START, END)
    monkeypatch.setattr(config, "CACHE_TTL_S", 0)

    result = service.get_prices("TTWO", START, END)

    assert len(source.requests) == 2
    assert not result.is_stale


def test_old_cache_is_used_if_the_source_fails(source, monkeypatch):
    first = service.get_prices("TTWO", START, END)
    monkeypatch.setattr(config, "CACHE_TTL_S", 0)
    source.works = False

    result = service.get_prices("TTWO", START, END)

    pd.testing.assert_frame_equal(result.frame, first.frame, check_freq=False)
    assert result.is_stale


def test_longer_period_is_downloaded_again(source):
    service.get_prices("TTWO", date(2026, 11, 4), END)

    result = service.get_prices("TTWO", START, date(2026, 11, 5))

    assert len(result.frame) == 4
    assert source.requests[-1] == (START, END)  # the saved days are kept too


def test_error_if_there_is_no_price_at_all(source):
    source.works = False

    with pytest.raises(SourceError):
        service.get_prices("TTWO", START, END)


def test_damaged_cache_file_is_ignored(source, cache_dir):
    (cache_dir / "TTWO.parquet").write_text("not a parquet file")

    assert not service.get_prices("TTWO", START, END).is_stale


def test_second_source_is_used_if_the_first_fails(source, prices, monkeypatch):
    backup = FakeSource(prices)
    backup.name = "Backup"
    source.works = False
    monkeypatch.setattr(service, "SOURCES", [source, backup])

    assert service.get_prices("TTWO", START, END).source == "Backup"


def test_start_must_be_before_end():
    with pytest.raises(ValueError):
        service.get_prices("TTWO", END, START)
