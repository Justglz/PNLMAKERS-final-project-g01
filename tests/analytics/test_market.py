import pandas as pd
import pytest

from src.analytics.market import align


def series(dates, values):
    return pd.Series(values, index=pd.DatetimeIndex(dates, name="date"))


def test_only_common_dates_are_kept():
    # SONY has no price on the 2nd, the index has none on the 4th
    closes = {
        "TTWO": series(
            ["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"], [1.0, 2.0, 3.0, 4.0]
        ),
        "SONY": series(["2026-11-05", "2026-11-04", "2026-11-03"], [30.0, 20.0, 10.0]),
        "^NDX": series(["2026-11-02", "2026-11-03", "2026-11-05"], [100.0, 200.0, 300.0]),
    }

    frame = align(closes)

    assert list(frame.columns) == ["TTWO", "SONY", "^NDX"]
    assert list(frame.index) == [pd.Timestamp("2026-11-03"), pd.Timestamp("2026-11-05")]
    assert frame.loc["2026-11-05"].tolist() == [4.0, 30.0, 300.0]


def test_missing_value_is_removed():
    closes = {
        "TTWO": series(["2026-11-02", "2026-11-03"], [1.0, float("nan")]),
        "^NDX": series(["2026-11-02", "2026-11-03"], [100.0, 200.0]),
    }

    assert list(align(closes).index) == [pd.Timestamp("2026-11-02")]


def test_error_if_no_series():
    with pytest.raises(ValueError):
        align({})


def test_error_if_no_common_date():
    closes = {
        "TTWO": series(["2026-11-02"], [1.0]),
        "^NDX": series(["2026-11-03"], [100.0]),
    }

    with pytest.raises(ValueError):
        align(closes)
