from __future__ import annotations


class Position:
    def __init__(self) -> None:
        self.quantity: float = 0.0
        self.avg_cost: float = 0.0

    def add(self, qty: float, price: float) -> None:
        total_cost = self.avg_cost * self.quantity + price * qty
        self.quantity += qty
        self.avg_cost = total_cost / self.quantity if self.quantity > 0 else 0.0

    def remove(self, qty: float) -> None:
        self.quantity -= qty
        if self.quantity <= 0:
            self.quantity = 0.0
            self.avg_cost = 0.0

    def unrealized_pnl(self, current_price: float) -> float:
        return (current_price - self.avg_cost) * self.quantity


class Portfolio:
    def __init__(self, cash: float = 100000.0) -> None:
        self.cash: float = cash
        self.positions: dict[str, Position] = {}

    def buy(self, symbol: str, quantity: float, price: float) -> None:
        cost = price * quantity
        if cost > self.cash:
            return
        self.cash -= cost
        if symbol not in self.positions:
            self.positions[symbol] = Position()
        self.positions[symbol].add(quantity, price)

    def sell(self, symbol: str, quantity: float, price: float) -> None:
        if symbol not in self.positions:
            return
        pos = self.positions[symbol]
        if quantity > pos.quantity:
            quantity = pos.quantity
        proceeds = price * quantity
        self.cash += proceeds
        pos.remove(quantity)
        if pos.quantity <= 0:
            del self.positions[symbol]

    def total_value(self, prices: dict[str, float]) -> float:
        value = self.cash
        for symbol, pos in self.positions.items():
            price = prices.get(symbol, pos.avg_cost)
            value += pos.unrealized_pnl(price) + pos.avg_cost * pos.quantity
        return value
