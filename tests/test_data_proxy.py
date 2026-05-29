import pandas as pd
import numpy as np
from ai_quant.core.strategy import DataProxy, Bar


def _make_df(n: int = 5) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame({
        "open":   np.arange(100, 100 + n, dtype=float),
        "high":   np.arange(105, 105 + n, dtype=float),
        "low":    np.arange(95, 95 + n, dtype=float),
        "close":  np.arange(102, 102 + n, dtype=float),
        "volume": np.arange(1000, 1000 + n, dtype=float),
    }, index=dates)


def test_data_proxy_length():
    df = _make_df(10)
    proxy = DataProxy(df)
    assert len(proxy) == 10


def test_data_proxy_current_bar():
    df = _make_df(3)
    proxy = DataProxy(df)
    bar = proxy.current
    assert bar.open == 100.0
    assert bar.close == 102.0
    assert bar.index == 0


def test_data_proxy_advance():
    df = _make_df(3)
    proxy = DataProxy(df)
    proxy.advance()
    bar = proxy.current
    assert bar.open == 101.0
    assert bar.index == 1


def test_data_proxy_series_access():
    df = _make_df(5)
    proxy = DataProxy(df)
    proxy.advance()  # now at index 1
    close_series = proxy.close
    assert len(close_series) == 2  # [0, 1]
    assert close_series.iloc[-1] == 103.0


def test_data_proxy_has_next():
    df = _make_df(2)
    proxy = DataProxy(df)
    assert proxy.has_next
    proxy.advance()
    assert not proxy.has_next


def test_bar_repr():
    df = _make_df(1)
    proxy = DataProxy(df)
    bar = proxy.current
    assert "Bar(" in repr(bar)
