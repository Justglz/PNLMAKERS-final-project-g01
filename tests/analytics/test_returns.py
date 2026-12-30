import pandas as pd
import pytest

from src.analytics.returns import cumulative_return, rebase, relative_performance, simple_returns


def series(values):
    dates = pd.date_range("2026-11-02", periods=len(values), name="date")
    return pd.Series(values, index=dates, dtype=float)


def test_simple_returns_by_hand():
    returns = simple_returns(series([100, 110, 99]))

    # 110 / 100 - 1 = 0.10 and 99 / 110 - 1 = -0.10
    assert returns.tolist() == pytest.approx([0.10, -0.10])
    assert returns.index[0] == pd.Timestamp("2026-11-03")


def test_simple_returns_on_a_dataframe():
    frame = pd.DataFrame({"TTWO": series([100, 110]), "^NDX": series([200, 190])})

    returns = simple_returns(frame)

    assert returns.loc["2026-11-03"].tolist() == pytest.approx([0.10, -0.05])


def test_one_day_gives_no_return():
    assert simple_returns(series([100])).empty


def test_rebase_starts_at_exactly_100():
    rebased = rebase(series([50, 75, 25]))

    assert rebased.iloc[0] == 100.0
    assert rebased.tolist() == pytest.approx([100, 150, 50])


def test_rebase_on_a_dataframe():
    frame = pd.DataFrame({"TTWO": series([20, 30]), "^NDX": series([400, 300])})

    rebased = rebase(frame)

    assert rebased.iloc[0].tolist() == [100.0, 100.0]
    assert rebased.iloc[1].tolist() == pytest.approx([150, 75])


def test_cumulative_return_by_hand():
    assert cumulative_return(series([100, 90, 120])) == pytest.approx(0.20)


def test_relative_performance_by_hand():
    asset = series([100, 110, 120])
    bench = series([100, 105, 110])

    # day 2: +10 % - 5 % = 0.05, day 3: +20 % - 10 % = 0.10
    assert relative_performance(asset, bench).tolist() == pytest.approx([0, 0.05, 0.10])


@pytest.mark.parametrize("function", [rebase, cumulative_return])
def test_error_if_no_price(function):
    with pytest.raises(ValueError):
        function(series([]))


def test_error_if_not_aligned():
    asset = series([100, 110])
    bench = series([100, 105, 110])

    with pytest.raises(ValueError):
        relative_performance(asset, bench)
