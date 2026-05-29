from __future__ import annotations

from datetime import datetime
from typing import Protocol

import pandas as pd


class DataProvider(Protocol):
    def get_bars(self, symbol: str, timeframe: str,
                 start: datetime | str, end: datetime | str) -> pd.DataFrame:
        """Return OHLCV data. Columns: open, high, low, close, volume. Index: DatetimeIndex."""
        ...

    def get_symbols(self) -> list[str]:
        """Return available symbols."""
        ...
