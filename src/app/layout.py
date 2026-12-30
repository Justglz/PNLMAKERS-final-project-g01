"""The page: titles, controls and empty places that the callbacks fill."""

from dash import dcc, html

from src.analytics.events import load_events
from src.config import BENCHMARK, INSTRUMENTS, REFRESH_MS

# A list and not a dict: Dash would turn the keys of a dict into text, and we need numbers.
PERIODS = [
    {"label": "1 month", "value": 1},
    {"label": "3 months", "value": 3},
    {"label": "6 months", "value": 6},
    {"label": "1 year", "value": 12},
]


def build_layout() -> html.Main:
    return html.Main(
        [
            _header(),
            html.Div(id="status", role="status"),
            html.P(id="period-text"),
            html.Section(id="cards", className="cards"),
            html.Section(
                [
                    dcc.Checklist(
                        id="show-events",
                        options=[{"label": "Show the GTA VI events", "value": "events"}],
                        value=["events"],
                    ),
                    _chart("price-chart"),
                    _chart("relative-chart"),
                    _chart("drawdown-chart"),
                ]
            ),
            _event_section(),
            html.Footer("Educational project. This is not investment advice."),
            dcc.Interval(id="refresh", interval=REFRESH_MS),
        ]
    )


def _header() -> html.Header:
    stocks = " and ".join(f"{item.name}, {item.yahoo}" for item in INSTRUMENTS)
    return html.Header(
        [
            html.H1("MarketPulse"),
            html.P(f"{stocks} compared with the {BENCHMARK.name}, {BENCHMARK.yahoo}."),
            html.Label("Period", htmlFor="period"),
            dcc.RadioItems(id="period", options=PERIODS, value=12, inline=True),
            html.Label("Stocks", htmlFor="stocks"),
            dcc.Checklist(
                id="stocks",
                options={item.yahoo: item.name for item in INSTRUMENTS},
                value=[item.yahoo for item in INSTRUMENTS],
                inline=True,
            ),
        ]
    )


def _event_section() -> html.Section:
    events = load_events()
    release = events.loc[events["kind"] == "release", "date"].iloc[0]
    return html.Section(
        [
            html.H2("Effect of an event"),
            html.Label("Event", htmlFor="event"),
            dcc.Dropdown(
                id="event",
                options=[
                    {"label": f"{event.date:%Y-%m-%d}: {event.label}", "value": _day(event.date)}
                    for event in events.itertuples()
                ],
                value=_day(release),
                clearable=False,
            ),
            html.Label("Stock", htmlFor="event-stock"),
            dcc.RadioItems(
                id="event-stock",
                options={item.yahoo: item.name for item in INSTRUMENTS},
                value=INSTRUMENTS[0].yahoo,
                inline=True,
            ),
            _chart("event-chart"),
            html.P(id="event-text"),
            html.P(
                "How to read it: the abnormal return is the return of the stock minus the return "
                "expected from the Nasdaq 100. The line adds these differences day after day. "
                "If it goes up, the stock did better than expected. The line starts 10 sessions "
                "before the event, so it can include other news. It does not prove a cause.",
                className="note",
            ),
        ]
    )


def _chart(chart_id: str) -> dcc.Graph:
    """An empty chart. Without the Plotly toolbar, which hides the title on a phone."""
    return dcc.Graph(id=chart_id, config={"displayModeBar": False})


def _day(date) -> str:
    return f"{date:%Y-%m-%d}"
