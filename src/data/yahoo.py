"""Download daily prices from Yahoo Finance."""

from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta

import pandas as pd
import yfinance as yf
from tenacity import retry, retry_if_exception_type, stop_after_attempt, wait_fixed

from src.data.schema import COLUMNS, PRICE_COLUMNS, validate
from src.data.source import SourceError

TIMEOUT_S = 10  # for one request, but one download can send several requests
MAX_WAIT_S = 15  # for the whole download. Gunicorn stops a page that takes more than 30 s.

# A download that hangs keeps its thread, so we never have more than 3 of them.
_threads = ThreadPoolExecutor(max_workers=3)

# By default yfinance hides its errors and returns an empty table.
yf.config.debug.hide_exceptions = False


class YahooSource:
    name = "Yahoo Finance"

    def history(self, ticker: str, start: date, end: date) -> pd.DataFrame:
        download = _threads.submit(_download, ticker, start, end)
        try:
            return validate(_clean(download.result(timeout=MAX_WAIT_S)))
        except SourceError:
            raise
        except TimeoutError as error:
            download.cancel()  # useful only if it has not started yet
            raise SourceError("Yahoo takes too long to respond") from error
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
