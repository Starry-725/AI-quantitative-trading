import pandas as pd
from ai_quant.indicators.ta import SMA, EMA


def test_sma_basic():
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    result = SMA(s, 3)
    assert pd.isna(result.iloc[0])
    assert pd.isna(result.iloc[1])
    assert result.iloc[2] == 2.0
    assert result.iloc[3] == 3.0
    assert result.iloc[4] == 4.0


def test_sma_period_1():
    s = pd.Series([10.0, 20.0, 30.0])
    result = SMA(s, 1)
    assert list(result) == [10.0, 20.0, 30.0]


def test_ema_basic():
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    result = EMA(s, 3)
    assert len(result) == 5
    assert not result.isna().all()
