from __future__ import annotations

from pathlib import Path

import pandas as pd


class CsvProvider:
    def __init__(self, directory: str) -> None:
        self._dir = Path(directory)

    def get_bars(self, symbol: str, timeframe: str,
                 start: str, end: str) -> pd.DataFrame:
        path = self._dir / f"{symbol}_{timeframe}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {path}")
        df = pd.read_csv(path, index_col=0, parse_dates=True)
        mask = (df.index >= pd.Timestamp(start)) & (df.index <= pd.Timestamp(end))
        return df.loc[mask, ["open", "high", "low", "close", "volume"]]

    def get_symbols(self) -> list[str]:
        symbols = []
        for f in self._dir.glob("*_*.csv"):
            symbol = f.stem.rsplit("_", 1)[0]
            if symbol not in symbols:
                symbols.append(symbol)
        return sorted(symbols)
