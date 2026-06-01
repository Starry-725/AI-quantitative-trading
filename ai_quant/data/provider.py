from __future__ import annotations

from datetime import datetime
from typing import Protocol

import pandas as pd


class DataProvider(Protocol):
    def get_bars(self, symbol: str, timeframe: str,
                 start: datetime | str, end: datetime | str) -> pd.DataFrame:
        """返回 OHLCV 数据。列名：open, high, low, close, volume。索引：DatetimeIndex。"""
        ...

    def get_symbols(self) -> list[str]:
        """返回可用的标的列表。"""
        ...
