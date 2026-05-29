from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

from ai_quant.analysis.metrics import calc_metrics
from ai_quant.core.strategy import DataProxy, Strategy
from ai_quant.execution.order import Order, OrderStatus
from ai_quant.execution.portfolio import Portfolio
from ai_quant.execution.broker import SimBroker


@dataclass
class BacktestResult:
    initial_cash: float
    final_value: float
    equity_curve: pd.Series
    trades: list[Order] = field(default_factory=list)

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


class BacktestEngine:
    def __init__(self, cash: float = 100000.0, slippage: float = 0.001,
                 commission: float = 0.0) -> None:
        self.cash = cash
        self.slippage = slippage
        self.commission = commission

    def run(self, strategy_cls: type[Strategy], data: pd.DataFrame) -> BacktestResult:
        if len(data) == 0:
            return BacktestResult(
                initial_cash=self.cash,
                final_value=self.cash,
                equity_curve=pd.Series(dtype=float),
            )

        strategy = strategy_cls()
        data_proxy = DataProxy(data)
        portfolio = Portfolio(cash=self.cash)
        broker = SimBroker(portfolio, self.slippage, self.commission)

        strategy.data = data_proxy
        strategy.portfolio = portfolio
        strategy._pending_orders = []

        # Allow init() to compute indicators on full data
        data_proxy._pos = len(data) - 1
        strategy.init()
        data_proxy._pos = 0

        equity_values = []
        all_trades: list[Order] = []

        for i in range(len(data)):
            # Strategy sees current bar and places orders
            strategy.next()

            # Process any pending orders at current bar's close
            current_bar = data_proxy.current
            for order in strategy._pending_orders:
                broker.submit(order, current_bar.close)
                if order.status == OrderStatus.FILLED:
                    all_trades.append(order)
                    strategy.on_order(order)
            strategy._pending_orders.clear()

            # Track equity
            prices = {}
            for sym, pos in portfolio.positions.items():
                prices[sym] = current_bar.close
            equity_values.append(portfolio.total_value(prices))

            # Advance to next bar
            if data_proxy.has_next:
                data_proxy.advance()

        final_prices = {}
        for sym, pos in portfolio.positions.items():
            final_prices[sym] = data_proxy.current.close

        return BacktestResult(
            initial_cash=self.cash,
            final_value=portfolio.total_value(final_prices),
            equity_curve=pd.Series(equity_values, index=data.index),
            trades=all_trades,
        )
