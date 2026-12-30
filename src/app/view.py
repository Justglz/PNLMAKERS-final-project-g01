"""Prepare what the callbacks show: load the prices, call the analytics, build the page parts."""

from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from datetime import date

import pandas as pd
import plotly.graph_objects as go
from dash import html

from src.analytics.events import event_study
from src.analytics.market import align, beta
from src.analytics.returns import cumulative_return, relative_performance, simple_returns
from src.analytics.risk import annualised_vol, drawdown, max_drawdown, sharpe
from src.app import figures
from src.config import BENCHMARK, INSTRUMENTS
from src.data.service import PriceResult, get_prices
from src.data.source import SourceError

SERIES = {item.yahoo: item for item in [*INSTRUMENTS, BENCHMARK]}
TICKERS = list(SERIES)

# The study of the first event (May 2025) needs 130 sessions before it.
# We always ask for the same period, so one saved file per ticker is enough for the whole page.
HISTORY_START = date(2024, 9, 1)


@dataclass(frozen=True)
class Market:
    prices: dict[str, PriceResult]
    missing: list[str]  # tickers without any price


# --- Data ---


def with_benchmark(stocks: list[str]) -> list[str]:
    """The chosen stocks and the index, always in the same order."""
    return [ticker for ticker in TICKERS if ticker in stocks or ticker == BENCHMARK.yahoo]


def load_market(tickers: list[str]) -> Market:
    """Get the prices of each ticker. One failure does not stop the others."""
    # In parallel: if Yahoo is slow, we wait for one ticker and not for the sum of the three.
    with ThreadPoolExecutor() as pool:
        results = dict(zip(tickers, pool.map(_load, tickers), strict=True))
    return Market(
        prices={ticker: result for ticker, result in results.items() if result},
        missing=[ticker for ticker, result in results.items() if result is None],
    )


def _load(ticker: str) -> PriceResult | None:
    try:
        return get_prices(ticker, HISTORY_START, date.today())
    except SourceError:
        return None


def aligned_closes(market: Market) -> pd.DataFrame:
    """Closing prices on the common dates, or an empty table if there is nothing to compare."""
    try:
        return align({ticker: result.frame["close"] for ticker, result in market.prices.items()})
    except ValueError:
        return pd.DataFrame()


def select_period(market: Market, months: int) -> pd.DataFrame:
    """Keep the last months of the aligned prices."""
    closes = aligned_closes(market)
    if closes.empty:
        return closes
    return closes.loc[closes.index[-1] - pd.DateOffset(months=months) :]


def study_event(market: Market, ticker: str, event_date: str) -> tuple[pd.DataFrame, str | None]:
    """Return the event study, or an empty table and a message that explains the problem."""
    if market.missing:
        return pd.DataFrame(), f"No study: no prices available for {_names(market.missing)}."
    try:
        returns = simple_returns(aligned_closes(market))
        return event_study(returns[ticker], returns[BENCHMARK.yahoo], event_date), None
    except (KeyError, ValueError) as error:
        return pd.DataFrame(), f"No study for this event: {error}."


# --- Texts ---


def status(market: Market) -> list[html.P]:
    """Banners about missing, old or incomplete prices. Empty if everything is fine."""
    messages = []
    if market.missing:
        messages.append(f"No prices available for {_names(market.missing)}. Try again later.")

    stale = [ticker for ticker, result in market.prices.items() if result.is_stale]
    if stale:
        messages.append(
            f"The source does not respond. For {_names(stale)}, these are the last saved prices, "
            "not up-to-date data."
        )

    last_days = {ticker: result.frame.index[-1] for ticker, result in market.prices.items()}
    late = [ticker for ticker, day in last_days.items() if day < max(last_days.values())]
    if late:
        messages.append(
            f"The prices of {_names(late)} stop earlier than the others. "
            "The comparison uses the common dates only."
        )
    return [html.P(message, className="banner") for message in messages]


def period_text(closes: pd.DataFrame) -> str:
    if closes.empty:
        return "No data to show for this period."
    first, last = closes.index[0], closes.index[-1]
    return (
        f"From {first:%Y-%m-%d} to {last:%Y-%m-%d}, {len(closes)} common sessions. "
        "Daily closing prices in USD, adjusted for dividends and splits."
    )


def event_text(study: pd.DataFrame, ticker: str) -> str:
    return (
        f"{SERIES[ticker].name}: abnormal return of {_percent(study.loc[0, 'abnormal'])} on day 0, "
        f"and {_percent(study['car'].iloc[-1])} in total "
        f"from day {study.index[0]} to day {study.index[-1]}."
    )


def _names(tickers: list[str]) -> str:
    return ", ".join(SERIES[ticker].name for ticker in tickers)


def _percent(value: float) -> str:
    return f"{value * 100:+.1f} %"


# --- Cards ---


def cards(tickers: list[str], market: Market, closes: pd.DataFrame) -> list[html.Article]:
    return [_card(ticker, market, closes) for ticker in tickers]


def _card(ticker: str, market: Market, closes: pd.DataFrame) -> html.Article:
    item = SERIES[ticker]
    title = html.H2(f"{item.name}, {ticker}")
    if ticker in market.missing:
        return html.Article([title, html.P("No prices available.")], className="card")

    result = market.prices[ticker]
    last = result.frame["close"]
    rows = _indicators(ticker, closes) if not closes.empty else {}
    return html.Article(
        [
            title,
            html.P(f"{last.iloc[-1]:,.2f} {item.currency}", className="price"),
            html.P(f"Last price of {last.index[-1]:%Y-%m-%d}"),
            html.Dl([html.Div([html.Dt(name), html.Dd(value)]) for name, value in rows.items()]),
            html.P(
                f"{result.source}, retrieved {result.fetched_at:%Y-%m-%d %H:%M} UTC",
                className="note",
            ),
        ],
        className="card",
    )


def _indicators(ticker: str, closes: pd.DataFrame) -> dict[str, str]:
    close = closes[ticker]
    returns = simple_returns(closes)
    rows = {"Performance": _percent(cumulative_return(close))}

    compared = ticker != BENCHMARK.yahoo and BENCHMARK.yahoo in closes
    if compared:
        gap = relative_performance(close, closes[BENCHMARK.yahoo]).iloc[-1]
        rows["Difference with the Nasdaq 100"] = f"{gap * 100:+.1f} points"

    try:
        rows["Annualised volatility"] = f"{annualised_vol(returns[ticker]) * 100:.1f} %"
        rows["Sharpe ratio (risk-free rate 0 %)"] = f"{sharpe(returns[ticker]):.2f}"
        rows["Maximum loss from a top"] = _percent(max_drawdown(close))
        if compared:
            rows["Beta"] = f"{beta(returns[ticker], returns[BENCHMARK.yahoo]):.2f}"
    except ValueError:
        rows["Risk indicators"] = "not enough data"
    return rows


# --- Charts ---


def price_chart(closes: pd.DataFrame, events: pd.DataFrame | None) -> go.Figure:
    figure = figures.price_figure(closes, events)
    if not closes.empty:
        # The events are recent. Their labels go to the left, and the axis stops at the last day,
        # otherwise the labels push the axis into the next years on a phone.
        figure.update_annotations(xanchor="right")
        figure.update_xaxes(range=[closes.index[0], closes.index[-1]])
    return _finish(figure, closes)


def relative_chart(closes: pd.DataFrame) -> go.Figure:
    relatives = pd.DataFrame()
    if BENCHMARK.yahoo in closes:
        relatives = pd.DataFrame(
            {
                ticker: relative_performance(closes[ticker], closes[BENCHMARK.yahoo])
                for ticker in closes.columns.drop(BENCHMARK.yahoo)
            }
        )
    return _finish(figures.relative_figure(relatives), closes)


def drawdown_chart(closes: pd.DataFrame) -> go.Figure:
    return _finish(figures.drawdown_figure(closes.apply(drawdown)), closes)


def event_chart(study: pd.DataFrame, ticker: str) -> go.Figure:
    title = f"Abnormal return of {SERIES[ticker].name}"
    return _finish(figures.event_figure(study, title), study)


def _finish(figure: go.Figure, data: pd.DataFrame) -> go.Figure:
    """Same look for all the charts, readable on a phone."""
    figure.update_layout(
        template="plotly_white",
        legend={"orientation": "h", "y": -0.25},
        margin={"l": 50, "r": 15, "t": 50, "b": 40},
        # Plotly keeps the zoom of the user at each refresh, until the shown data changes.
        uirevision=f"{data.index[0]} {data.index[-1]}" if len(data) else "empty",
    )
    return figure
