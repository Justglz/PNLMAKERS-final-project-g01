"""Dash application. Gunicorn starts it with src.app.main:server."""

from dash import Dash, html

app = Dash(__name__, title="MarketPulse")
server = app.server

app.layout = html.Main(
    [
        html.H1("MarketPulse"),
        html.P("Video game stocks compared with the Nasdaq 100."),
    ]
)
