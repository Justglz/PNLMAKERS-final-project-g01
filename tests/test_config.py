from src.config import BENCHMARK, INSTRUMENTS


def test_instruments_have_unique_tickers():
    instruments = [BENCHMARK, *INSTRUMENTS]

    assert len({item.yahoo for item in instruments}) == 5
    assert len({item.bloomberg for item in instruments}) == 5
