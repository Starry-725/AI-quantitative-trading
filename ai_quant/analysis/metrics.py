from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class PerformanceMetrics:
    total_return: float
    annualized_return: float
    max_drawdown: float
    sharpe_ratio: float
    sortino_ratio: float
    win_rate: float
    profit_factor: float
    trade_count: int
    avg_holding_bars: float


def calc_metrics(equity_curve: pd.Series,
                 risk_free_rate: float = 0.0,
                 trading_days: int = 252) -> PerformanceMetrics:
    if len(equity_curve) < 2:
        return PerformanceMetrics(0, 0, 0, 0, 0, 0, 0, 0, 0)

    returns = equity_curve.pct_change().dropna()
    n_days = len(equity_curve)

    total_return = (equity_curve.iloc[-1] / equity_curve.iloc[0]) - 1
    years = n_days / trading_days
    annualized = (1 + total_return) ** (1 / years) - 1 if years > 0 else 0

    peak = equity_curve.expanding().max()
    drawdown = (equity_curve - peak) / peak
    max_dd = abs(drawdown.min())

    if returns.std() > 0:
        sharpe = (returns.mean() * trading_days - risk_free_rate) / (returns.std() * np.sqrt(trading_days))
    else:
        sharpe = 0.0

    downside = returns[returns < 0]
    if len(downside) > 0 and downside.std() > 0:
        sortino = (returns.mean() * trading_days - risk_free_rate) / (downside.std() * np.sqrt(trading_days))
    else:
        sortino = 0.0

    return PerformanceMetrics(
        total_return=total_return,
        annualized_return=annualized,
        max_drawdown=max_dd,
        sharpe_ratio=sharpe,
        sortino_ratio=sortino,
        win_rate=0.0,
        profit_factor=0.0,
        trade_count=0,
        avg_holding_bars=0.0,
    )
