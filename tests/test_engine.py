import pandas as pd
import numpy as np

from ai_quant.core.engine import BacktestEngine
from ai_quant.core.strategy import Strategy
from ai_quant.indicators.ta import SMA


class BuyAndHoldStrategy(Strategy):
    def init(self):
        self.bought = False

    def next(self):
        if not self.bought and self.data.current.index == 0:
            self.buy("TEST", 10)
            self.bought = True


class SmaCrossStrategy(Strategy):
    def init(self):
        self.sma_short = SMA(self.data.close, 3)
        self.sma_long = SMA(self.data.close, 5)

    def next(self):
        if len(self.data.close) < 5:
            return
        if self.sma_short.iloc[-1] > self.sma_long.iloc[-1] and self.position is None:
            self.buy("TEST", 10)
        elif self.sma_short.iloc[-1] < self.sma_long.iloc[-1] and self.position is not None:
            self.sell("TEST", 10)


def _make_trend_df(n: int = 50) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    prices = np.concatenate([np.arange(100, 120), np.arange(120, 100, -1),
                             np.arange(100, 100 + n - 40)])
    prices = prices[:n]
    return pd.DataFrame({
        "open":   prices,
        "high":   prices + 2,
        "low":    prices - 2,
        "close":  prices + 1,
        "volume": np.full(n, 1000.0),
    }, index=dates)


def test_engine_run_returns_result():
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(BuyAndHoldStrategy, _make_trend_df(10))
    assert result is not None
    assert result.initial_cash == 100000.0


def test_engine_buy_and_hold():
    df = _make_trend_df(10)
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(BuyAndHoldStrategy, df)
    assert len(result.trades) >= 1
    assert result.equity_curve is not None
    assert len(result.equity_curve) == 10


def test_engine_sma_cross_generates_trades():
    df = _make_trend_df(50)
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(SmaCrossStrategy, df)
    assert len(result.trades) >= 2


def test_engine_empty_data():
    engine = BacktestEngine(cash=100000.0)
    df = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    result = engine.run(BuyAndHoldStrategy, df)
    assert len(result.trades) == 0
