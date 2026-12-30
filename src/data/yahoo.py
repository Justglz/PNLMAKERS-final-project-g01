"""Download daily prices from Yahoo Finance."""

from datetime import date, timedelta

import pandas as pd
import yfinance as yf
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from src.data.schema import COLUMNS, PRICE_COLUMNS, validate
from src.data.source import SourceError

TIMEOUT_S = 10

# By default yfinance hides its errors and returns an empty table.
yf.config.debug.hide_exceptions = False


class YahooSource:
    name = "Yahoo Finance"

    def history(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        try:
            raw = _download(ticker, start, end)
            return validate(_clean(raw))
        except SourceError:
            raise
        except Exception as error:
            # yfinance can raise many kinds of errors. The rest of the app only knows SourceError.
            raise SourceError(str(error)) from error


# Network errors are OSError. A second try is useless for an unknown ticker, for example.
@retry(
    retry=retry_if_exception_type(OSError),
    stop=stop_after_attempt(2),
    wait=wait_fixed(1),
    reraise=True,
)
def _download(ticker: str, start: date, end: date) -> pd.DataFrame:
    return yf.Ticker(ticker).history(
        start=start,
        end=end + timedelta(days=1),  # Yahoo does not include the end date
        interval="1d",
        auto_adjust=True,  # adjust for dividends and splits
        timeout=TIMEOUT_S,
    )


def _clean(raw: pd.DataFrame) -> pd.DataFrame:
    """Convert the Yahoo table to our format."""
    frame = raw.rename(columns=str.lower)[COLUMNS]
    # Keep the local trading day and remove the time zone.
    frame.index = frame.index.tz_localize(None).normalize().as_unit("ns").rename("date")
    # The row of the current day can be empty before the market opens.
    return frame.dropna(subset=PRICE_COLUMNS)
