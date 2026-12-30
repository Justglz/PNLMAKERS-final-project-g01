"""Link the controls to the page. The work is done in view.py."""

from dash import Input, Output, callback

from src.analytics.events import load_events
from src.app import view


@callback(
    Output("status", "children"),
    Output("period-text", "children"),
    Output("cards", "children"),
    Output("price-chart", "figure"),
    Output("relative-chart", "figure"),
    Output("drawdown-chart", "figure"),
    Input("period", "value"),
    Input("stocks", "value"),
    Input("show-events", "value"),
    Input("refresh", "n_intervals"),
)
def update_overview(months, stocks, show_events, _):
    """Everything that depends on the period and the chosen stocks."""
    tickers = view.with_benchmark(stocks)
    market = view.load_market(tickers)
    closes = view.select_period(market, months)
    events = load_events() if show_events else None
    return (
        view.status(market),
        view.period_text(closes),
        view.cards(tickers, market, closes),
        view.price_chart(closes, events),
        view.relative_chart(closes),
        view.drawdown_chart(closes),
    )


@callback(
    Output("event-chart", "figure"),
    Output("event-text", "children"),
    Input("event", "value"),
    Input("event-stock", "value"),
    Input("refresh", "n_intervals"),
)
def update_event(event_date, ticker, _):
    """The event section. It does not depend on the period."""
    market = view.load_market([ticker, view.BENCHMARK.yahoo])
    study, problem = view.study_event(market, ticker, event_date)
    return view.event_chart(study, ticker), problem or view.event_text(study, ticker)
