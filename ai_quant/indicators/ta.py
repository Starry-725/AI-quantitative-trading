from __future__ import annotations

import pandas as pd


def SMA(series: pd.Series, period: int) -> pd.Series:
    return series.rolling(window=period).mean()


def EMA(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()
