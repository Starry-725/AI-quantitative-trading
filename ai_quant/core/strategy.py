from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass(frozen=True)
class Bar:
    open: float
    high: float
    low: float
    close: float
    volume: float
    index: int
    timestamp: pd.Timestamp | None = None

    def __repr__(self) -> str:
        return (f"Bar(open={self.open}, high={self.high}, low={self.low}, "
                f"close={self.close}, volume={self.volume}, index={self.index})")


class DataProxy:
    """Provides access to OHLCV data for strategies."""

    def __init__(self, df: pd.DataFrame) -> None:
        self._df = df
        self._pos = 0

    def __len__(self) -> int:
        return len(self._df)

    @property
    def has_next(self) -> bool:
        return self._pos < len(self._df) - 1

    def advance(self) -> None:
        self._pos += 1

    @property
    def current(self) -> Bar:
        row = self._df.iloc[self._pos]
        ts = self._df.index[self._pos] if isinstance(self._df.index, pd.DatetimeIndex) else None
        return Bar(
            open=float(row["open"]),
            high=float(row["high"]),
            low=float(row["low"]),
            close=float(row["close"]),
            volume=float(row["volume"]),
            index=self._pos,
            timestamp=ts,
        )

    @property
    def open(self) -> pd.Series:
        return self._df["open"].iloc[: self._pos + 1]

    @property
    def high(self) -> pd.Series:
        return self._df["high"].iloc[: self._pos + 1]

    @property
    def low(self) -> pd.Series:
        return self._df["low"].iloc[: self._pos + 1]

    @property
    def close(self) -> pd.Series:
        return self._df["close"].iloc[: self._pos + 1]

    @property
    def volume(self) -> pd.Series:
        return self._df["volume"].iloc[: self._pos + 1]


from ai_quant.execution.order import Order, OrderSide
from ai_quant.execution.portfolio import Portfolio, Position


class Strategy:
    data: DataProxy
    portfolio: Portfolio
    _pending_orders: list[Order]

    def __init_subclass__(cls, **kwargs):
        super().__init_subclass__(**kwargs)

    def init(self) -> None:
        pass

    def next(self) -> None:
        pass

    def on_order(self, order: Order) -> None:
        pass

    @property
    def position(self) -> Position | None:
        if not hasattr(self, 'portfolio'):
            return None
        pos = self.portfolio.positions.get("AAPL")
        return pos if pos and pos.quantity > 0 else None

    def buy(self, symbol: str = "AAPL", quantity: int = 1) -> None:
        if not hasattr(self, '_pending_orders'):
            self._pending_orders = []
        self._pending_orders.append(
            Order(symbol=symbol, side=OrderSide.BUY, quantity=quantity)
        )

    def sell(self, symbol: str = "AAPL", quantity: int = 1) -> None:
        if not hasattr(self, '_pending_orders'):
            self._pending_orders = []
        self._pending_orders.append(
            Order(symbol=symbol, side=OrderSide.SELL, quantity=quantity)
        )
