from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum, auto


class OrderSide(Enum):
    BUY = auto()
    SELL = auto()


class OrderType(Enum):
    MARKET = auto()
    LIMIT = auto()


class OrderStatus(Enum):
    PENDING = auto()
    FILLED = auto()
    CANCELLED = auto()


@dataclass
class Order:
    symbol: str
    side: OrderSide
    quantity: float
    order_type: OrderType = OrderType.MARKET
    price: float | None = None
    status: OrderStatus = OrderStatus.PENDING
    fill_price: float | None = None
    fill_time: datetime | None = None

    def fill(self, price: float, time: datetime) -> None:
        self.status = OrderStatus.FILLED
        self.fill_price = price
        self.fill_time = time

    def cancel(self) -> None:
        self.status = OrderStatus.CANCELLED

    @property
    def cost(self) -> float:
        if self.fill_price is None:
            return 0.0
        return self.fill_price * self.quantity
