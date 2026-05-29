from __future__ import annotations

from datetime import datetime

from ai_quant.execution.order import Order, OrderSide, OrderType, OrderStatus
from ai_quant.execution.portfolio import Portfolio, Position
from ai_quant.execution.risk import RiskChecker


class SimBroker:
    def __init__(self, portfolio: Portfolio, slippage: float = 0.001,
                 commission: float = 0.0) -> None:
        self.portfolio = portfolio
        self.slippage = slippage
        self.commission = commission
        self.risk = RiskChecker()
        self._pending: list[Order] = []

    def submit(self, order: Order, current_price: float) -> Order:
        if not self.risk.check(order, self.portfolio, current_price):
            order.cancel()
            return order

        if order.order_type == OrderType.LIMIT:
            self._pending.append(order)
            return order

        price = self._apply_slippage(current_price, order.side)
        cost = price * order.quantity
        commission_cost = cost * self.commission

        if order.side == OrderSide.BUY:
            if cost + commission_cost > self.portfolio.cash:
                order.cancel()
                return order
            self.portfolio.cash -= cost + commission_cost
            if order.symbol not in self.portfolio.positions:
                self.portfolio.positions[order.symbol] = Position()
            self.portfolio.positions[order.symbol].add(order.quantity, price)
        else:
            if order.symbol not in self.portfolio.positions:
                order.cancel()
                return order
            pos = self.portfolio.positions[order.symbol]
            if order.quantity > pos.quantity:
                order.cancel()
                return order
            self.portfolio.cash += cost - commission_cost
            pos.remove(order.quantity)
            if pos.quantity <= 0:
                del self.portfolio.positions[order.symbol]

        order.fill(price, datetime.now())
        return order

    def cancel(self, order: Order) -> bool:
        if order in self._pending:
            self._pending.remove(order)
            order.cancel()
            return True
        return False

    def _apply_slippage(self, price: float, side: OrderSide) -> float:
        if side == OrderSide.BUY:
            return price * (1 + self.slippage)
        return price * (1 - self.slippage)
