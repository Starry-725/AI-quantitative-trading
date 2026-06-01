from __future__ import annotations

import pandas as pd

from ai_quant.data.storage import ParquetCache


class ApiProvider:
    def __init__(self, cache_dir: str = ".cache/data") -> None:
        self._cache = ParquetCache(cache_dir)

    def get_bars(self, symbol: str, timeframe: str,
                 start: str, end: str) -> pd.DataFrame:
        cache_key = f"{symbol}_{timeframe}_{start}_{end}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        import yfinance as yf
        interval_map = {"1d": "1d", "1h": "1h", "5m": "5m", "1m": "1m"}
        interval = interval_map.get(timeframe, "1d")
        df = yf.download(symbol, start=start, end=end, interval=interval)
        # yfinance 对单标的返回 MultiIndex 列，需展平
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = [c[0] for c in df.columns]
        df.columns = [c.lower() for c in df.columns]
        df = df[["open", "high", "low", "close", "volume"]]
        self._cache.put(cache_key, df)
        return df

    def get_symbols(self) -> list[str]:
        return []
