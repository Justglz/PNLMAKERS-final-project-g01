import pandas as pd
import pytest

from src.app.figures import (
    COLORS,
    drawdown_figure,
    event_figure,
    price_figure,
    relative_figure,
)


@pytest.fixture
def closes():
    dates = pd.date_range("2026-11-16", periods=4, name="date")
    return pd.DataFrame(
        {"TTWO": [200.0, 204.0, 216.0, 214.0], "^NDX": [27000.0, 27100.0, 27200.0, 27300.0]},
        index=dates,
    )


def test_price_figure_in_base_100(closes):
    figure = price_figure(closes)

    assert [trace.name for trace in figure.data] == ["TTWO", "^NDX"]
    assert figure.data[0].y[0] == 100.0
    assert figure.data[0].line.color == COLORS["TTWO"]
    assert figure.layout.yaxis.title.text.startswith("Base 100")


def test_price_figure_only_shows_events_in_the_period(closes):
    events = pd.DataFrame(
        {
            "date": pd.to_datetime(["2026-11-18", "2025-05-02"]),
            "label": ["First reviews", "First delay"],
        }
    )

    figure = price_figure(closes, events)

    assert [note.text for note in figure.layout.annotations] == ["First reviews"]


def test_close_events_have_labels_at_different_heights(closes):
    events = pd.DataFrame(
        {"date": pd.to_datetime(["2026-11-18", "2026-11-19"]), "label": ["Reviews", "Release"]}
    )

    heights = [note.y for note in price_figure(closes, events).layout.annotations]

    assert heights[0] != heights[1]


def test_relative_figure_in_percentage_points(closes):
    relatives = pd.DataFrame({"TTWO": [0.0, 0.05]}, index=closes.index[:2])

    figure = relative_figure(relatives)

    assert list(figure.data[0].y) == pytest.approx([0, 5])


def test_event_figure_marks_day_0():
    study = pd.DataFrame(
        {
            "asset": [0.0, 0.06],
            "expected": [0.0, 0.01],
            "abnormal": [0.0, 0.05],
            "car": [0.0, 0.05],
        },
        index=pd.RangeIndex(-1, 1, name="relative_day"),
    )

    figure = event_figure(study)

    assert len(figure.data) == 2
    assert figure.layout.annotations[0].text == "Day 0"


def test_drawdown_figure_in_percent(closes):
    figure = drawdown_figure(pd.DataFrame({"TTWO": [0.0, -0.25]}, index=closes.index[:2]))

    assert list(figure.data[0].y) == pytest.approx([0, -25])


@pytest.mark.parametrize(
    "make_figure", [price_figure, relative_figure, event_figure, drawdown_figure]
)
def test_empty_data_gives_a_message(make_figure):
    figure = make_figure(pd.DataFrame())

    assert len(figure.data) == 0
    assert figure.layout.annotations[0].text == "No data for this period"
