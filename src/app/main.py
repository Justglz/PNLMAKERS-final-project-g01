"""Dash application. Gunicorn starts it with src.app.main:server."""

from dash import Dash

from src.app import callbacks  # noqa: F401  (the import registers the callbacks)
from src.app.layout import build_layout

app = Dash(__name__, title="MarketPulse")
server = app.server

app.layout = build_layout
