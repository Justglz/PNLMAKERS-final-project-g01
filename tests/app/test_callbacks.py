import json

import pandas as pd
import pytest
from plotly.utils import PlotlyJSONEncoder

from src.app.callbacks import update_event, update_overview

RELEASE = "2026-11-19"
STOCKS = ["TTWO", "SONY"]


def text(component):
    """The content of a part of the page, as the browser receives it."""
    return json.dumps(component, cls=PlotlyJSONEncoder, ensure_ascii=False)


def test_normal_prices(market):
    page = update_overview(12, STOCKS, ["events"], None)
    status, period, cards, prices, relative, drawdown = page

    assert status == []
    assert "From 2025-12-30 to 2026-12-30" in period
    assert len(cards) == 3
    assert "USD" in text(cards[0]) and "2026-12-30 09:30 UTC" in text(cards[0])
    assert [line.name for line in prices.data] == ["TTWO", "SONY", "^NDX"]
    assert [line.name for line in relative.data] == ["TTWO", "SONY"]
    assert len(drawdown.data) == 3


@pytest.mark.parametrize(
    "months, first_day", [(1, "2026-11-30"), (3, "2026-09-30"), (6, "2026-06-30")]
)
def test_period_changes_the_first_day(market, months, first_day):
    _, period, _, prices, *_ = update_overview(months, STOCKS, [], None)

    assert f"From {first_day}" in period
    assert prices.data[0].y[0] == 100


def test_events_can_be_hidden(market):
    shown = update_overview(12, STOCKS, ["events"], None)[3]
    hidden = update_overview(12, STOCKS, [], None)[3]

    assert len(shown.layout.annotations) == 2
    assert len(hidden.layout.annotations) == 0


def test_event_labels_do_not_stretch_the_axis(market):
    prices = update_overview(12, STOCKS, ["events"], None)[3]

    assert prices.layout.xaxis.range == (pd.Timestamp("2025-12-30"), pd.Timestamp("2026-12-30"))
    assert {note.xanchor for note in prices.layout.annotations} == {"right"}


def test_only_the_stocks_are_compared_with_the_index(market):
    cards = update_overview(12, STOCKS, [], None)[2]

    compared = ["Difference with the Nasdaq 100" in text(card) for card in cards]
    assert compared == [True, True, False]


@pytest.mark.parametrize("stocks", [["TTWO"], ["SONY"], []])
def test_only_the_chosen_stocks_are_shown(market, stocks):
    status, _, cards, prices, relative, drawdown = update_overview(12, stocks, [], None)

    assert status == []
    assert len(cards) == len(stocks) + 1
    assert [line.name for line in prices.data] == [*stocks, "^NDX"]
    assert [line.name for line in relative.data] == stocks
    assert len(drawdown.data) == len(stocks) + 1


def test_old_prices_show_a_banner(market):
    market.stale = {"TTWO", "SONY", "^NDX"}

    status, _, _, prices, *_ = update_overview(12, STOCKS, [], None)

    assert "last saved prices, not up-to-date data" in text(status)
    assert len(prices.data) == 3


def test_one_missing_stock_does_not_hide_the_others(market):
    market.down = {"SONY"}

    status, _, cards, prices, relative, _ = update_overview(12, STOCKS, [], None)

    assert "No prices available for Sony (ADR)" in text(status)
    assert "No prices available" in text(cards[1])
    assert [line.name for line in prices.data] == ["TTWO", "^NDX"]
    assert [line.name for line in relative.data] == ["TTWO"]


def test_missing_index_does_not_hide_the_stocks(market):
    market.down = {"^NDX"}

    _, _, cards, prices, relative, _ = update_overview(12, STOCKS, [], None)

    assert "Performance" in text(cards[0])
    assert [line.name for line in prices.data] == ["TTWO", "SONY"]
    assert relative.layout.annotations[0].text == "No data for this period"


def test_no_price_at_all_gives_messages(market):
    market.down = {"TTWO", "SONY", "^NDX"}

    status, period, cards, prices, *_ = update_overview(12, STOCKS, ["events"], None)

    assert "Try again later" in text(status)
    assert period == "No data to show for this period."
    assert len(cards) == 3
    assert prices.layout.annotations[0].text == "No data for this period"


def test_a_series_that_stops_early_is_reported(market):
    market.frames["SONY"] = market.frames["SONY"].iloc[:-10]

    status, period, *_ = update_overview(12, STOCKS, [], None)

    assert "Sony (ADR) stop earlier" in text(status)
    assert "to 2026-12-16" in period


def test_two_common_days_are_not_enough_for_the_risk(market):
    market.frames = {ticker: frame.iloc[-2:] for ticker, frame in market.frames.items()}

    cards = update_overview(12, STOCKS, [], None)[2]

    assert "not enough data" in text(cards[0])


def test_event_study(market):
    figure, message = update_event(RELEASE, "TTWO", None)

    assert len(figure.data) == 2
    assert "Take-Two Interactive" in message
    assert "from day -10 to day 20" in message


def test_first_event_has_enough_history(market):
    figure, _ = update_event("2025-05-02", "SONY", None)

    assert len(figure.data) == 2


@pytest.mark.parametrize("ticker", ["TTWO", "^NDX"])
def test_event_without_prices_gives_a_message(market, ticker):
    market.down = {ticker}

    figure, message = update_event(RELEASE, "TTWO", None)

    assert len(figure.data) == 0
    assert "no prices available" in message


def test_event_without_enough_history_gives_a_message(market):
    market.frames = {
        ticker: frame.loc[pd.Timestamp("2026-10-01") :] for ticker, frame in market.frames.items()
    }

    figure, message = update_event(RELEASE, "TTWO", None)

    assert len(figure.data) == 0
    assert "not enough history" in message
