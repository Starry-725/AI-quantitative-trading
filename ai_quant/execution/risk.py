from __future__ import annotations

from ai_quant.execution.order import Order
from ai_quant.execution.portfolio import Portfolio


class RiskChecker:
    def __init__(self, max_position_pct: float = 1.0,
                 max_loss_pct: float = 1.0) -> None:
        self.max_position_pct = max_position_pct
        self.max_loss_pct = max_loss_pct

    def check(self, order: Order, portfolio: Portfolio,
              current_price: float) -> bool:
        if order.side.value == 2:  # SELL
            return True

        order_value = order.quantity * current_price
        total_value = portfolio.total_value({})

        if total_value > 0 and order_value / total_value > self.max_position_pct:
            return False

        if order_value > portfolio.cash:
            return False

        return True
