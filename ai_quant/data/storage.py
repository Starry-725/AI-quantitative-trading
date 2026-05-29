from __future__ import annotations

from pathlib import Path

import pandas as pd


class ParquetCache:
    def __init__(self, directory: str = ".cache/data") -> None:
        self._dir = Path(directory)
        self._dir.mkdir(parents=True, exist_ok=True)

    def get(self, key: str) -> pd.DataFrame | None:
        path = self._dir / f"{key}.parquet"
        if path.exists():
            return pd.read_parquet(path)
        return None

    def put(self, key: str, df: pd.DataFrame) -> None:
        path = self._dir / f"{key}.parquet"
        df.to_parquet(path)
