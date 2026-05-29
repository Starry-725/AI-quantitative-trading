import numpy as np
import pandas as pd

from ai_quant.core.engine import BacktestEngine
from ai_quant.examples.sma_cross import SmaCrossStrategy


def _make_trending_data(n: int = 200) -> pd.DataFrame:
    dates = pd.date_range("2023-01-01", periods=n, freq="D")
    np.random.seed(42)
    prices = 100 + np.cumsum(np.random.randn(n) * 0.5)
    return pd.DataFrame({
        "open":   prices,
        "high":   prices + abs(np.random.randn(n)),
        "low":    prices - abs(np.random.randn(n)),
        "close":  prices + np.random.randn(n) * 0.2,
        "volume": np.random.randint(1000, 10000, n).astype(float),
    }, index=dates)


def test_sma_cross_strategy_end_to_end():
    df = _make_trending_data(200)
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(SmaCrossStrategy, df)

    assert result.initial_cash == 100000.0
    assert result.final_value > 0
    assert len(result.equity_curve) == 200
    assert result.total_return is not None
    assert len(result.trades) >= 2


def test_sma_cross_summary_output(capsys):
    df = _make_trending_data(200)
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(SmaCrossStrategy, df)
    result.summary()
    captured = capsys.readouterr()
    assert "Total Return" in captured.out
    assert "Sharpe Ratio" in captured.out
