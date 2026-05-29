import pytest
import pandas as pd
from ai_quant.analysis.report import BacktestResult


def test_backtest_result_summary(capsys):
    equity = pd.Series(
        [100000, 105000, 102000, 108000],
        index=pd.date_range("2024-01-01", periods=4),
    )
    result = BacktestResult(
        initial_cash=100000.0,
        final_value=108000.0,
        equity_curve=equity,
    )
    result.summary()
    captured = capsys.readouterr()
    assert "Total Return" in captured.out


def test_backtest_result_total_return():
    equity = pd.Series([100000, 110000])
    result = BacktestResult(
        initial_cash=100000.0,
        final_value=110000.0,
        equity_curve=equity,
    )
    assert result.total_return == pytest.approx(0.1)
