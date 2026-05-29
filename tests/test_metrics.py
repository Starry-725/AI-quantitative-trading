import pandas as pd
import pytest
from ai_quant.analysis.metrics import PerformanceMetrics, calc_metrics


def test_metrics_basic():
    equity = pd.Series([100000, 105000, 102000, 108000, 112000])
    m = calc_metrics(equity)
    assert isinstance(m, PerformanceMetrics)
    assert m.total_return == pytest.approx(0.12)
    assert m.max_drawdown > 0


def test_metrics_flat():
    equity = pd.Series([100000, 100000, 100000])
    m = calc_metrics(equity)
    assert m.total_return == 0.0
    assert m.max_drawdown == 0.0
    assert m.sharpe_ratio == 0.0
