import threading
from datetime import date

import pandas as pd
import pytest
from tenacity import wait_none

from src.data import yahoo
from src.data.source import SourceError

START, END = date(2026, 11, 2), date(2026, 11, 6)


@pytest.fixture
def fake_yahoo(monkeypatch):
    """Replace yfinance: each call returns the next answer, or raises it if it is an error."""
    calls = []
    answers = []

    class FakeTicker:
        def __init__(self, ticker):
            self.ticker = ticker

        def history(self, **options):
            calls.append(options)
            answer = answers.pop(0)
            if isinstance(answer, Exception):
                raise answer
            return answer

    monkeypatch.setattr(yahoo.yf, "Ticker", FakeTicker)
    monkeypatch.setattr(yahoo._download.retry, "wait", wait_none())
    return calls, answers


def yahoo_format(prices):
    """The same prices, as Yahoo sends them."""
    raw = prices.rename(columns=str.capitalize).tz_localize("America/New_York")
    return raw.rename_axis("Date").assign(Dividends=0.0, **{"Stock Splits": 0.0})


def test_yahoo_table_is_converted_to_our_format(fake_yahoo, prices):
    calls, answers = fake_yahoo
    answers.append(yahoo_format(prices))

    frame = yahoo.YahooSource().history("TTWO", START, END)

    pd.testing.assert_frame_equal(frame, prices, check_freq=False)
    assert calls[0]["end"] == date(2026, 11, 7)  # so that 6 November is included
    assert calls[0]["auto_adjust"] is True


def test_empty_last_row_is_removed(fake_yahoo, prices):
    _, answers = fake_yahoo
    raw = yahoo_format(prices)
    raw.loc[raw.index[-1], ["Open", "High", "Low", "Close"]] = float("nan")
    answers.append(raw)

    frame = yahoo.YahooSource().history("TTWO", START, END)

    assert len(frame) == 4


def test_network_error_is_tried_again(fake_yahoo, prices):
    calls, answers = fake_yahoo
    answers.extend([ConnectionError("network down"), yahoo_format(prices)])

    yahoo.YahooSource().history("TTWO", START, END)

    assert len(calls) == 2


def test_other_errors_are_not_tried_again(fake_yahoo):
    calls, answers = fake_yahoo
    answers.append(ValueError("unknown ticker"))

    with pytest.raises(SourceError):
        yahoo.YahooSource().history("WRONG", START, END)

    assert len(calls) == 1


def test_a_download_that_hangs_is_stopped(monkeypatch):
    end_of_test = threading.Event()
    monkeypatch.setattr(yahoo, "_download", lambda *_: end_of_test.wait())
    monkeypatch.setattr(yahoo, "MAX_WAIT_S", 0.05)

    with pytest.raises(SourceError, match="too long"):
        yahoo.YahooSource().history("TTWO", START, END)

    end_of_test.set()
