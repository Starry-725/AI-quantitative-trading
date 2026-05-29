from __future__ import annotations

import asyncio

import pandas as pd

from ai_quant.core.strategy import DataProxy, Strategy
from ai_quant.execution.order import OrderStatus
from ai_quant.execution.portfolio import Portfolio
from ai_quant.execution.broker import SimBroker


class LiveEngine:
    def __init__(self, cash: float = 100000.0, data_provider=None,
                 slippage: float = 0.001, commission: float = 0.0) -> None:
        self.portfolio = Portfolio(cash=cash)
        self._broker = SimBroker(self.portfolio, slippage, commission)
        self._data_provider = data_provider
        self.running = False

    async def start(self, strategy_cls: type[Strategy], symbols: list[str],
                    max_bars: int | None = None) -> None:
        strategy = strategy_cls()
        strategy._pending_orders = []
        strategy.portfolio = self.portfolio

        df = self._data_provider.get_bars(symbols[0], "1d", "2020-01-01", "2024-12-31")
        data_proxy = DataProxy(df)
        strategy.data = data_proxy

        strategy.init()
        self.running = True
        bar_count = 0

        while self.running:
            if max_bars and bar_count >= max_bars:
                break
            if not data_proxy.has_next:
                break

            data_proxy.advance()
            current_bar = data_proxy.current

            for order in strategy._pending_orders:
                self._broker.submit(order, current_bar.close)
                if order.status == OrderStatus.FILLED:
                    strategy.on_order(order)
            strategy._pending_orders.clear()

            strategy.next()
            bar_count += 1

            await asyncio.sleep(0)

        self.running = False

    def stop(self) -> None:
        self.running = False
