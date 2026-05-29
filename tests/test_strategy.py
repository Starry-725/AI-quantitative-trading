import pandas as pd
import numpy as np

from ai_quant.core.strategy import Strategy, DataProxy
from ai_quant.execution.portfolio import Portfolio


class TestStrategy(Strategy):
    def init(self):
        self.signal = False

    def next(self):
        if self.signal:
            self.buy("AAPL", 10)


def _make_df(n: int = 5) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame({
        "open":   np.arange(100, 100 + n, dtype=float),
        "high":   np.arange(105, 105 + n, dtype=float),
        "low":    np.arange(95, 95 + n, dtype=float),
        "close":  np.arange(102, 102 + n, dtype=float),
        "volume": np.arange(1000, 1000 + n, dtype=float),
    }, index=dates)


def test_strategy_has_data_and_portfolio():
    s = TestStrategy()
    df = _make_df()
    s.data = DataProxy(df)
    s.portfolio = Portfolio(cash=100000.0)
    assert s.data is not None
    assert s.portfolio is not None


def test_strategy_buy_creates_order():
    s = TestStrategy()
    s.data = DataProxy(_make_df())
    s.portfolio = Portfolio(cash=100000.0)
    s._pending_orders = []
    s.signal = True
    s.next()
    assert len(s._pending_orders) == 1
    assert s._pending_orders[0].symbol == "AAPL"


def test_strategy_position_property():
    s = TestStrategy()
    s.data = DataProxy(_make_df())
    s.portfolio = Portfolio(cash=100000.0)
    s._pending_orders = []
    assert s.position is None
    s.portfolio.buy("AAPL", 10, 100.0)
    assert s.position is not None
    assert s.position.quantity == 10
