import pandas as pd
import pytest

from src.data.schema import validate
from src.data.source import SourceError


def test_correct_prices_are_accepted(prices):
    assert validate(prices) is prices


@pytest.mark.parametrize(
    "break_prices",
    [
        lambda frame: frame.iloc[:0],
        lambda frame: frame.drop(columns="close"),
        lambda frame: frame.astype(str),
        lambda frame: frame.reset_index(drop=True),
        lambda frame: frame.tz_localize("UTC"),
        lambda frame: frame.iloc[::-1],
        lambda frame: pd.concat([frame, frame.iloc[-1:]]),
        lambda frame: frame.assign(close=float("nan")),
        lambda frame: frame.assign(low=0.0),
    ],
    ids=[
        "empty",
        "missing column",
        "text values",
        "no dates",
        "time zone",
        "not sorted",
        "duplicate date",
        "missing value",
        "zero price",
    ],
)
def test_wrong_prices_are_rejected(prices, break_prices):
    with pytest.raises(SourceError):
        validate(break_prices(prices))
