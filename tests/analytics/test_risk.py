import math

import pandas as pd
import pytest

from src.analytics.market import beta
from src.analytics.risk import annualised_vol, drawdown, max_drawdown, sharpe


def series(values):
    dates = pd.date_range("2026-11-02", periods=len(values), name="date")
    return pd.Series(values, index=dates, dtype=float)


def test_annualised_vol_by_hand():
    # std of [0.01, -0.01] with ddof=1 is 0.01 * sqrt(2)
    expected = 0.01 * math.sqrt(2) * math.sqrt(252)

    assert annualised_vol(series([0.01, -0.01])) == pytest.approx(expected)


def test_sharpe_by_hand():
    # mean 0.02, std 0.01 * sqrt(2), so Sharpe = sqrt(2) * sqrt(252)
    assert sharpe(series([0.01, 0.03])) == pytest.approx(math.sqrt(2) * math.sqrt(252))


def test_sharpe_with_a_risk_free_rate():
    # rf = 25.2 % per year, so 0.001 per day: mean excess return = 0.02 - 0.001 = 0.019
    expected = 0.019 / (0.01 * math.sqrt(2)) * math.sqrt(252)

    assert sharpe(series([0.01, 0.03]), rf=0.252) == pytest.approx(expected)


def test_sharpe_error_if_no_volatility():
    with pytest.raises(ValueError):
        sharpe(series([0.0, 0.0, 0.0]))


@pytest.mark.parametrize("function", [annualised_vol, sharpe])
def test_error_if_less_than_two_returns(function):
    with pytest.raises(ValueError):
        function(series([0.01]))


def test_drawdown_by_hand():
    close = series([100, 120, 90, 130])

    # top is 120 on day 2, so day 3 is 90 / 120 - 1 = -0.25
    assert drawdown(close).tolist() == pytest.approx([0, 0, -0.25, 0])
    assert max_drawdown(close) == pytest.approx(-0.25)


def test_drawdown_error_if_no_price():
    with pytest.raises(ValueError):
        drawdown(series([]))


def test_beta_by_hand():
    # cov(asset, index) = 0.000283 and var(index) = 0.000633, so beta = 17 / 38 = 0.447
    # a wrong formula std(asset) / std(index) would give about 0.607
    asset = series([0.02, -0.01, 0.01])
    bench = series([0.01, -0.02, 0.03])

    assert beta(asset, bench) == pytest.approx(17 / 38)


def test_beta_error_if_index_does_not_move():
    with pytest.raises(ValueError):
        beta(series([0.01, 0.02]), series([0.0, 0.0]))


def test_beta_error_if_not_aligned():
    with pytest.raises(ValueError):
        beta(series([0.01, 0.02, 0.03]), series([0.01, 0.02]))
