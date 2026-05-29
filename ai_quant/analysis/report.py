from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from ai_quant.analysis.metrics import calc_metrics


@dataclass
class BacktestResult:
    initial_cash: float
    final_value: float
    equity_curve: pd.Series
    trades: list = field(default_factory=list)

    @property
    def total_return(self) -> float:
        return (self.final_value - self.initial_cash) / self.initial_cash

    def summary(self) -> None:
        m = calc_metrics(self.equity_curve)
        print(f"Total Return:   {m.total_return:.2%}")
        print(f"Annualized:     {m.annualized_return:.2%}")
        print(f"Max Drawdown:   {m.max_drawdown:.2%}")
        print(f"Sharpe Ratio:   {m.sharpe_ratio:.2f}")
        print(f"Sortino Ratio:  {m.sortino_ratio:.2f}")
        print(f"Trades:         {len(self.trades)}")
        print(f"Final Value:    ${self.final_value:,.2f}")

    def plot(self, benchmark: pd.Series | None = None) -> None:
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(12, 6))
        ax.plot(self.equity_curve.index, self.equity_curve.values,
                label="Strategy", linewidth=1.5)
        if benchmark is not None:
            scaled = benchmark / benchmark.iloc[0] * self.initial_cash
            ax.plot(scaled.index, scaled.values,
                    label="Benchmark", linewidth=1, alpha=0.7)
        ax.set_title("Equity Curve")
        ax.set_ylabel("Value ($)")
        ax.legend()
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()

    def plot_drawdown(self) -> None:
        import matplotlib.pyplot as plt
        peak = self.equity_curve.expanding().max()
        dd = (self.equity_curve - peak) / peak * 100
        fig, ax = plt.subplots(figsize=(12, 3))
        ax.fill_between(dd.index, dd.values, 0, alpha=0.4, color="red")
        ax.set_title("Drawdown (%)")
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        plt.show()
