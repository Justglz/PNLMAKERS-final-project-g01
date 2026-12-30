import numpy as np
import pandas as pd
import pytest

from src.analytics.events import event_study, load_events

ALPHA, BETA = 0.001, 1.5


def returns_with_shocks(shocks=None, size=200):
    """Index returns at random, stock returns = ALPHA + BETA x index, plus shocks."""
    dates = pd.bdate_range("2026-01-05", periods=size, name="date")
    bench = pd.Series(np.random.default_rng(0).normal(0, 0.01, size), index=dates)
    asset = ALPHA + BETA * bench
    for position, shock in (shocks or {}).items():
        asset.iloc[position] += shock
    return asset, bench


def test_shock_is_found_on_day_0():
    asset, bench = returns_with_shocks({150: 0.05})

    study = event_study(asset, bench, asset.index[150])

    assert list(study.columns) == ["asset", "expected", "abnormal", "car"]
    assert study.index[0] == -10 and study.index[-1] == 20
    assert study.loc[0, "abnormal"] == pytest.approx(0.05)
    assert study.loc[-1, "abnormal"] == pytest.approx(0, abs=1e-10)
    assert study["car"].iloc[-1] == pytest.approx(0.05)


def test_window_is_not_used_for_the_estimation():
    # a big shock 3 days before day 0 is in the window: if it entered the estimation,
    # alpha and beta would be wrong and the other days would not be 0
    asset, bench = returns_with_shocks({147: 0.30, 150: 0.05})

    study = event_study(asset, bench, asset.index[150])

    assert study.loc[-3, "abnormal"] == pytest.approx(0.30)
    assert study.loc[10, "abnormal"] == pytest.approx(0, abs=1e-10)


def test_closed_day_uses_the_next_session():
    asset, bench = returns_with_shocks({150: 0.05})
    saturday = asset.index[150] - pd.Timedelta(days=2)  # index[150] is a Monday

    assert asset.index[150].day_name() == "Monday"
    assert event_study(asset, bench, saturday).loc[0, "abnormal"] == pytest.approx(0.05)


def test_incomplete_window_after_the_event():
    asset, bench = returns_with_shocks()

    study = event_study(asset, bench, asset.index[190])

    assert study.index[-1] == 9  # only 9 sessions after day 0 are left


def test_error_if_not_enough_history():
    asset, bench = returns_with_shocks()

    with pytest.raises(ValueError):
        event_study(asset, bench, asset.index[50])


def test_error_if_event_after_the_last_date():
    asset, bench = returns_with_shocks()

    with pytest.raises(ValueError):
        event_study(asset, bench, "2030-01-01")


def test_events_file():
    events = load_events()

    assert list(events.columns) == ["date", "ticker", "label", "kind", "source_url"]
    assert 5 <= len(events) <= 8
    assert events["date"].is_monotonic_increasing
    assert events["source_url"].str.startswith("https://").all()
