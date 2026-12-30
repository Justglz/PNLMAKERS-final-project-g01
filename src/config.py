"""Project settings, shared by the data, analytics and app layers."""

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Instrument:
    yahoo: str
    bloomberg: str
    name: str
    currency: str


BENCHMARK = Instrument("^NDX", "NDX Index", "Nasdaq 100", "USD")

INSTRUMENTS = [
    Instrument("TTWO", "TTWO US Equity", "Take-Two Interactive", "USD"),
    Instrument("UBI.PA", "UBI FP Equity", "Ubisoft", "EUR"),
    Instrument("7974.T", "7974 JT Equity", "Nintendo", "JPY"),
    Instrument("SONY", "SONY US Equity", "Sony (ADR)", "USD"),
]

# These values can be changed with environment variables (see .env.example).
REFRESH_MS = int(os.getenv("REFRESH_MS", "60000"))
CACHE_DIR = Path(os.getenv("CACHE_DIR", "cache"))
CACHE_TTL_S = int(os.getenv("CACHE_TTL_S", "900"))
