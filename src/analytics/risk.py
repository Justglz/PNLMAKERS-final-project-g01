"""Risk indicators on daily data.

Returns are daily simple returns in decimal (0.01 = +1 %), from simple_returns().
Prices are daily closes. One year has about 252 trading days.
"""

import math

import pandas as pd

TRADING_DAYS = 252


def annualised_vol(returns: pd.Series, periods: int = TRADING_DAYS) -> float:
    """Annualised volatility: standard deviation of daily returns x sqrt(periods).

    Uses the sample standard deviation (ddof=1). Raise ValueError with less than 2 returns.
    """
    if len(returns) < 2:
        raise ValueError("at least 2 returns are needed")
    return float(returns.std(ddof=1) * math.sqrt(periods))


def sharpe(returns: pd.Series, rf: float = 0.0, periods: int = TRADING_DAYS) -> float:
    """Annualised Sharpe ratio: (mean daily return - rf / periods) / daily std x sqrt(periods).

    rf is the risk-free rate per year, in decimal (0.03 = 3 %).
    Raise ValueError with less than 2 returns, or if the volatility is zero.
    """
    if len(returns) < 2:
        raise ValueError("at least 2 returns are needed")
    std = returns.std(ddof=1)
    if std < 1e-12:
        raise ValueError("the volatility is zero, the Sharpe ratio is not defined")
    excess = returns.mean() - rf / periods
    return float(excess / std * math.sqrt(periods))


def drawdown(close: pd.Series) -> pd.Series:
    """Loss from the highest price seen so far: P_t / max(P_0..P_t) - 1.

    Always 0 or negative. -0.25 means the price is 25 % under its last top.
    Raise ValueError if there is no price.
    """
    if close.empty:
        raise ValueError("no prices")
    return close / close.cummax() - 1


def max_drawdown(close: pd.Series) -> float:
    """Worst drawdown over the period, as a negative decimal (-0.25 = -25 %)."""
    return float(drawdown(close).min())
