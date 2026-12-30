"""Plotly charts for the dashboard. They receive data and do no download."""

import pandas as pd
import plotly.graph_objects as go

from src.analytics.returns import rebase

# One fixed color per series, the same on every chart
COLORS = {"TTWO": "#1f77b4", "SONY": "#d62728", "^NDX": "#7f7f7f"}
OTHER_COLOR = "#2ca02c"

# Labels of events are put on 3 heights in turn, so that close dates can still be read
LABEL_HEIGHTS = [1.0, 0.92, 0.84]


def _color(ticker: str) -> str:
    return COLORS.get(ticker, OTHER_COLOR)


def _empty_figure(title: str) -> go.Figure:
    """A chart with a clear message instead of an empty white box."""
    figure = go.Figure()
    figure.update_layout(title=title, xaxis_visible=False, yaxis_visible=False)
    figure.add_annotation(text="No data for this period", showarrow=False, font_size=16)
    return figure


def price_figure(closes: pd.DataFrame, events: pd.DataFrame | None = None) -> go.Figure:
    """Prices in base 100 (one column per ticker), with the events as vertical lines."""
    title = "Price in base 100"
    if closes.empty:
        return _empty_figure(title)

    figure = go.Figure()
    for ticker, values in rebase(closes).items():
        figure.add_scatter(
            x=values.index, y=values, name=ticker, mode="lines", line_color=_color(ticker)
        )

    if events is not None:
        first, last = closes.index[0], closes.index[-1]
        shown = [event for event in events.itertuples() if first <= event.date <= last]
        for number, event in enumerate(shown):
            figure.add_vline(x=event.date, line_dash="dot", line_color="black")
            figure.add_annotation(
                x=event.date,
                y=LABEL_HEIGHTS[number % len(LABEL_HEIGHTS)],
                yref="paper",
                text=event.label,
                showarrow=False,
                xanchor="left",
                yanchor="top",
                font_size=10,
                bgcolor="rgba(255, 255, 255, 0.8)",
            )

    figure.update_layout(title=title, xaxis_title="Date", yaxis_title="Base 100 (first day = 100)")
    return figure


def relative_figure(relatives: pd.DataFrame) -> go.Figure:
    """Performance of each stock minus the Nasdaq 100, from relative_performance()."""
    title = "Performance against the Nasdaq 100"
    if relatives.empty:
        return _empty_figure(title)

    figure = go.Figure()
    for ticker, values in relatives.items():
        figure.add_scatter(
            x=values.index, y=values * 100, name=ticker, mode="lines", line_color=_color(ticker)
        )
    figure.add_hline(y=0, line_color="black", line_width=1)
    figure.update_layout(
        title=title, xaxis_title="Date", yaxis_title="Difference (percentage points)"
    )
    return figure


def event_figure(study: pd.DataFrame, title: str = "Effect of the event") -> go.Figure:
    """Abnormal returns (bars) and cumulated abnormal return (line) from event_study()."""
    if study.empty:
        return _empty_figure(title)

    figure = go.Figure()
    figure.add_bar(x=study.index, y=study["abnormal"] * 100, name="Abnormal return")
    figure.add_scatter(
        x=study.index, y=study["car"] * 100, name="Cumulated (CAR)", mode="lines+markers"
    )
    figure.add_vline(x=0, line_dash="dash", line_color="black")
    figure.add_annotation(x=0, y=1, yref="paper", text="Day 0", showarrow=False, yanchor="bottom")
    figure.update_layout(
        title=title, xaxis_title="Sessions from the event (day 0)", yaxis_title="Return (%)"
    )
    return figure


def drawdown_figure(drawdowns: pd.DataFrame) -> go.Figure:
    """Loss from the last top for each ticker, from drawdown()."""
    title = "Drawdown"
    if drawdowns.empty:
        return _empty_figure(title)

    figure = go.Figure()
    for ticker, values in drawdowns.items():
        figure.add_scatter(
            x=values.index, y=values * 100, name=ticker, mode="lines", line_color=_color(ticker)
        )
    figure.update_layout(title=title, xaxis_title="Date", yaxis_title="Drawdown (%)")
    return figure
