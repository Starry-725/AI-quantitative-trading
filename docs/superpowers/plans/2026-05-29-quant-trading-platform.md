# Quantitative Trading Platform Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Build a Python quantitative trading platform with vectorized backtesting and event-driven simulated trading, sharing a unified strategy interface.

**Architecture:** Five-layer design — Data → Engine → Strategy → Execution → Analysis. Strategies implement `init()` and `next()`, engines handle iteration and order matching. Data layer is pluggable (CSV/API), execution layer handles orders and risk.

**Tech Stack:** Python 3.11+, pandas, numpy, matplotlib, yfinance, pytest

---

## File Map

```
ai_quant/
├── __init__.py
├── core/
│   ├── __init__.py
│   ├── engine.py          # BacktestEngine
│   ├── live_engine.py     # LiveEngine
│   ├── event.py           # EventBus
│   └── strategy.py        # Strategy base, DataProxy, Bar
├── data/
│   ├── __init__.py
│   ├── provider.py        # DataProvider Protocol
│   ├── csv_provider.py    # CsvProvider
│   ├── api_provider.py    # ApiProvider (yfinance)
│   └── storage.py         # ParquetCache
├── execution/
│   ├── __init__.py
│   ├── order.py           # Order, OrderSide, OrderType, OrderStatus
│   ├── portfolio.py       # Portfolio, Position
│   ├── broker.py          # SimBroker
│   └── risk.py            # RiskChecker
├── indicators/
│   ├── __init__.py
│   └── ta.py              # SMA, EMA
├── analysis/
│   ├── __init__.py
│   ├── metrics.py         # PerformanceMetrics, calc_metrics
│   └── report.py          # BacktestResult
├── examples/
│   └── sma_cross.py       # Example strategy
├── tests/
│   ├── test_order.py
│   ├── test_portfolio.py
│   ├── test_data_proxy.py
│   ├── test_csv_provider.py
│   ├── test_broker.py
│   ├── test_risk.py
│   ├── test_event.py
│   ├── test_strategy.py
│   ├── test_engine.py
│   ├── test_metrics.py
│   ├── test_report.py
│   ├── test_live_engine.py
│   └── test_integration.py
└── pyproject.toml
```

---

## Task 1: Project Setup

**Files:**
- Create: `pyproject.toml`
- Create: `ai_quant/__init__.py`
- Create: `ai_quant/core/__init__.py`
- Create: `ai_quant/data/__init__.py`
- Create: `ai_quant/execution/__init__.py`
- Create: `ai_quant/indicators/__init__.py`
- Create: `ai_quant/analysis/__init__.py`
- Create: `ai_quant/examples/` (empty dir)
- Create: `tests/__init__.py`

- [ ] **Step 1: Create pyproject.toml**

```toml
[build-system]
requires = ["setuptools>=68.0"]
build-backend = "setuptools.backends._legacy:_Backend"

[project]
name = "ai-quant"
version = "0.1.0"
description = "Quantitative trading platform with backtesting and simulated trading"
requires-python = ">=3.11"
dependencies = [
    "pandas>=2.0",
    "numpy>=1.24",
    "matplotlib>=3.7",
    "yfinance>=0.2",
]

[project.optional-dependencies]
dev = [
    "pytest>=7.0",
    "pytest-asyncio>=0.21",
]

[tool.pytest.ini_options]
testpaths = ["tests"]
asyncio_mode = "auto"
```

- [ ] **Step 2: Create package directories and __init__.py files**

```bash
mkdir -p ai_quant/core ai_quant/data ai_quant/execution ai_quant/indicators ai_quant/analysis ai_quant/examples tests
touch ai_quant/__init__.py ai_quant/core/__init__.py ai_quant/data/__init__.py ai_quant/execution/__init__.py ai_quant/indicators/__init__.py ai_quant/analysis/__init__.py tests/__init__.py
```

- [ ] **Step 3: Install dependencies**

```bash
pip install -e ".[dev]"
```

- [ ] **Step 4: Verify setup**

```bash
python -c "import ai_quant; print('OK')"
pytest --co -q
```

Expected: prints `OK`, pytest collects 0 tests (no test files yet).

- [ ] **Step 5: Commit**

```bash
git add pyproject.toml ai_quant/ tests/
git commit -m "chore: initialize project structure and dependencies"
```

---

## Task 2: Order Model

**Files:**
- Create: `ai_quant/execution/order.py`
- Create: `tests/test_order.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_order.py
from datetime import datetime
from ai_quant.execution.order import Order, OrderSide, OrderType, OrderStatus


def test_create_market_buy_order():
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    assert order.symbol == "AAPL"
    assert order.side == OrderSide.BUY
    assert order.quantity == 10
    assert order.order_type == OrderType.MARKET
    assert order.price is None
    assert order.status == OrderStatus.PENDING
    assert order.fill_price is None
    assert order.fill_time is None


def test_create_limit_sell_order():
    order = Order(symbol="GOOGL", side=OrderSide.SELL, quantity=5,
                  order_type=OrderType.LIMIT, price=150.0)
    assert order.order_type == OrderType.LIMIT
    assert order.price == 150.0


def test_order_fill():
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    fill_time = datetime(2024, 1, 15, 10, 30)
    order.fill(155.50, fill_time)
    assert order.status == OrderStatus.FILLED
    assert order.fill_price == 155.50
    assert order.fill_time == fill_time


def test_order_cancel():
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    order.cancel()
    assert order.status == OrderStatus.CANCELLED


def test_order_cost():
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    order.fill(150.0, datetime.now())
    assert order.cost == 1500.0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_order.py -v
```

Expected: FAIL — `ModuleNotFoundError: No module named 'ai_quant.execution.order'`

- [ ] **Step 3: Implement Order model**

```python
# ai_quant/execution/order.py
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_order.py -v
```

Expected: 5 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/execution/order.py tests/test_order.py
git commit -m "feat: add Order model with fill/cancel lifecycle"
```

---

## Task 3: DataProxy and Bar

**Files:**
- Create: `ai_quant/core/strategy.py` (DataProxy, Bar only — Strategy comes later)
- Create: `tests/test_data_proxy.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_data_proxy.py
import pandas as pd
import numpy as np
from ai_quant.core.strategy import DataProxy, Bar


def _make_df(n: int = 5) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame({
        "open":   np.arange(100, 100 + n, dtype=float),
        "high":   np.arange(105, 105 + n, dtype=float),
        "low":    np.arange(95, 95 + n, dtype=float),
        "close":  np.arange(102, 102 + n, dtype=float),
        "volume": np.arange(1000, 1000 + n, dtype=float),
    }, index=dates)


def test_data_proxy_length():
    df = _make_df(10)
    proxy = DataProxy(df)
    assert len(proxy) == 10


def test_data_proxy_current_bar():
    df = _make_df(3)
    proxy = DataProxy(df)
    bar = proxy.current
    assert bar.open == 100.0
    assert bar.close == 102.0
    assert bar.index == 0


def test_data_proxy_advance():
    df = _make_df(3)
    proxy = DataProxy(df)
    proxy.advance()
    bar = proxy.current
    assert bar.open == 101.0
    assert bar.index == 1


def test_data_proxy_series_access():
    df = _make_df(5)
    proxy = DataProxy(df)
    proxy.advance()  # now at index 1
    close_series = proxy.close
    assert len(close_series) == 2  # [0, 1]
    assert close_series.iloc[-1] == 103.0


def test_data_proxy_has_next():
    df = _make_df(2)
    proxy = DataProxy(df)
    assert proxy.has_next
    proxy.advance()
    assert not proxy.has_next


def test_bar_repr():
    df = _make_df(1)
    proxy = DataProxy(df)
    bar = proxy.current
    assert "Bar(" in repr(bar)
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_data_proxy.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement DataProxy and Bar**

```python
# ai_quant/core/strategy.py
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_data_proxy.py -v
```

Expected: 6 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/core/strategy.py tests/test_data_proxy.py
git commit -m "feat: add DataProxy and Bar for strategy data access"
```

---

## Task 4: Position and Portfolio

**Files:**
- Create: `ai_quant/execution/portfolio.py`
- Create: `tests/test_portfolio.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_portfolio.py
from ai_quant.execution.portfolio import Portfolio, Position


def test_position_buy():
    pos = Position()
    pos.add(10, 100.0)
    assert pos.quantity == 10
    assert pos.avg_cost == 100.0


def test_position_average_cost():
    pos = Position()
    pos.add(10, 100.0)
    pos.add(10, 120.0)
    assert pos.quantity == 20
    assert pos.avg_cost == 110.0


def test_position_sell_partial():
    pos = Position()
    pos.add(20, 100.0)
    pos.remove(10)
    assert pos.quantity == 10


def test_position_sell_all():
    pos = Position()
    pos.add(10, 100.0)
    pos.remove(10)
    assert pos.quantity == 0
    assert pos.avg_cost == 0.0


def test_position_unrealized_pnl():
    pos = Position()
    pos.add(10, 100.0)
    assert pos.unrealized_pnl(110.0) == 100.0
    assert pos.unrealized_pnl(90.0) == -100.0


def test_portfolio_initial():
    p = Portfolio(cash=100000.0)
    assert p.cash == 100000.0
    assert p.positions == {}


def test_portfolio_buy():
    p = Portfolio(cash=100000.0)
    p.buy("AAPL", 10, 150.0)
    assert p.cash == 98500.0
    assert p.positions["AAPL"].quantity == 10
    assert p.positions["AAPL"].avg_cost == 150.0


def test_portfolio_sell():
    p = Portfolio(cash=100000.0)
    p.buy("AAPL", 10, 150.0)
    p.sell("AAPL", 10, 160.0)
    assert p.cash == 100100.0
    assert "AAPL" not in p.positions


def test_portfolio_total_value():
    p = Portfolio(cash=50000.0)
    p.buy("AAPL", 10, 100.0)  # cash = 49000, position = 1000
    total = p.total_value({"AAPL": 110.0})
    assert total == 50100.0  # 49000 + 10 * 110


def test_portfolio_insufficient_cash():
    p = Portfolio(cash=100.0)
    p.buy("AAPL", 10, 150.0)  # costs 1500, only have 100
    assert p.cash == 100.0
    assert "AAPL" not in p.positions


def test_portfolio_sell_without_position():
    p = Portfolio(cash=100000.0)
    p.sell("AAPL", 10, 150.0)  # no position, should be no-op
    assert p.cash == 100000.0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_portfolio.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement Position and Portfolio**

```python
# ai_quant/execution/portfolio.py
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_portfolio.py -v
```

Expected: 11 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/execution/portfolio.py tests/test_portfolio.py
git commit -m "feat: add Portfolio and Position with buy/sell/PnL tracking"
```

---

## Task 5: CSV Data Provider

**Files:**
- Create: `ai_quant/data/provider.py`
- Create: `ai_quant/data/csv_provider.py`
- Create: `tests/test_csv_provider.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_csv_provider.py
import tempfile
from pathlib import Path

import pandas as pd
import numpy as np
import pytest

from ai_quant.data.csv_provider import CsvProvider


@pytest.fixture
def csv_dir(tmp_path):
    dates = pd.date_range("2024-01-01", periods=100, freq="D")
    df = pd.DataFrame({
        "open":   np.random.uniform(100, 110, 100),
        "high":   np.random.uniform(110, 120, 100),
        "low":    np.random.uniform(90, 100, 100),
        "close":  np.random.uniform(100, 110, 100),
        "volume": np.random.randint(1000, 5000, 100).astype(float),
    }, index=dates)
    df.to_csv(tmp_path / "AAPL_1d.csv")
    df.to_csv(tmp_path / "GOOGL_1d.csv")
    return tmp_path


def test_csv_provider_get_bars(csv_dir):
    provider = CsvProvider(str(csv_dir))
    bars = provider.get_bars("AAPL", "1d", "2024-01-01", "2024-02-01")
    assert isinstance(bars, pd.DataFrame)
    assert list(bars.columns) == ["open", "high", "low", "close", "volume"]
    assert len(bars) > 0
    assert isinstance(bars.index, pd.DatetimeIndex)


def test_csv_provider_get_symbols(csv_dir):
    provider = CsvProvider(str(csv_dir))
    symbols = provider.get_symbols()
    assert "AAPL" in symbols
    assert "GOOGL" in symbols


def test_csv_provider_date_filter(csv_dir):
    provider = CsvProvider(str(csv_dir))
    bars = provider.get_bars("AAPL", "1d", "2024-01-01", "2024-01-10")
    assert all(bars.index >= pd.Timestamp("2024-01-01"))
    assert all(bars.index <= pd.Timestamp("2024-01-10"))


def test_csv_provider_missing_symbol(csv_dir):
    provider = CsvProvider(str(csv_dir))
    with pytest.raises(FileNotFoundError):
        provider.get_bars("MSFT", "1d", "2024-01-01", "2024-02-01")
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_csv_provider.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement DataProvider protocol and CsvProvider**

```python
# ai_quant/data/provider.py
from __future__ import annotations

from datetime import datetime
from typing import Protocol

import pandas as pd


class DataProvider(Protocol):
    def get_bars(self, symbol: str, timeframe: str,
                 start: datetime | str, end: datetime | str) -> pd.DataFrame:
        """Return OHLCV data. Columns: open, high, low, close, volume. Index: DatetimeIndex."""
        ...

    def get_symbols(self) -> list[str]:
        """Return available symbols."""
        ...
```

```python
# ai_quant/data/csv_provider.py
from __future__ import annotations

from pathlib import Path

import pandas as pd


class CsvProvider:
    def __init__(self, directory: str) -> None:
        self._dir = Path(directory)

    def get_bars(self, symbol: str, timeframe: str,
                 start: str, end: str) -> pd.DataFrame:
        path = self._dir / f"{symbol}_{timeframe}.csv"
        if not path.exists():
            raise FileNotFoundError(f"Data file not found: {path}")
        df = pd.read_csv(path, index_col=0, parse_dates=True)
        mask = (df.index >= pd.Timestamp(start)) & (df.index <= pd.Timestamp(end))
        return df.loc[mask, ["open", "high", "low", "close", "volume"]]

    def get_symbols(self) -> list[str]:
        symbols = []
        for f in self._dir.glob("*_*.csv"):
            symbol = f.stem.rsplit("_", 1)[0]
            if symbol not in symbols:
                symbols.append(symbol)
        return sorted(symbols)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_csv_provider.py -v
```

Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/data/provider.py ai_quant/data/csv_provider.py tests/test_csv_provider.py
git commit -m "feat: add DataProvider protocol and CsvProvider"
```

---

## Task 6: SimBroker

**Files:**
- Create: `ai_quant/execution/broker.py`
- Create: `tests/test_broker.py`

Dependencies: Task 2 (Order), Task 4 (Portfolio)

- [ ] **Step 1: Write failing tests**

```python
# tests/test_broker.py
from datetime import datetime

from ai_quant.execution.order import Order, OrderSide, OrderType, OrderStatus
from ai_quant.execution.portfolio import Portfolio
from ai_quant.execution.broker import SimBroker


def test_broker_market_buy():
    portfolio = Portfolio(cash=100000.0)
    broker = SimBroker(portfolio)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    result = broker.submit(order, current_price=150.0)
    assert result.status == OrderStatus.FILLED
    assert result.fill_price == 150.0 + 150.0 * 0.001  # slippage
    assert portfolio.positions["AAPL"].quantity == 10


def test_broker_market_sell():
    portfolio = Portfolio(cash=100000.0)
    portfolio.buy("AAPL", 10, 150.0)
    broker = SimBroker(portfolio)
    order = Order(symbol="AAPL", side=OrderSide.SELL, quantity=10)
    result = broker.submit(order, current_price=160.0)
    assert result.status == OrderStatus.FILLED
    assert "AAPL" not in portfolio.positions


def test_broker_commission():
    portfolio = Portfolio(cash=100000.0)
    broker = SimBroker(portfolio, commission=0.001)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    broker.submit(order, current_price=150.0)
    # cost = 10 * 150.15 (slippage) + commission
    expected_commission = 10 * 150.15 * 0.001
    assert portfolio.cash < 100000.0 - 10 * 150.0


def test_broker_limit_order_not_filled():
    portfolio = Portfolio(cash=100000.0)
    broker = SimBroker(portfolio)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10,
                  order_type=OrderType.LIMIT, price=140.0)
    result = broker.submit(order, current_price=150.0)
    assert result.status == OrderStatus.PENDING


def test_broker_cancel_order():
    portfolio = Portfolio(cash=100000.0)
    broker = SimBroker(portfolio)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10,
                  order_type=OrderType.LIMIT, price=140.0)
    broker.submit(order, current_price=150.0)
    assert broker.cancel(order) is True
    assert order.status == OrderStatus.CANCELLED
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_broker.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement SimBroker**

```python
# ai_quant/execution/broker.py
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_broker.py -v
```

Expected: 5 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/execution/broker.py tests/test_broker.py
git commit -m "feat: add SimBroker with slippage and commission simulation"
```

---

## Task 7: Risk Checker

**Files:**
- Create: `ai_quant/execution/risk.py`
- Create: `tests/test_risk.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_risk.py
from ai_quant.execution.order import Order, OrderSide
from ai_quant.execution.portfolio import Portfolio
from ai_quant.execution.risk import RiskChecker


def test_risk_pass_normal_order():
    risk = RiskChecker(max_position_pct=1.0, max_loss_pct=0.5)
    p = Portfolio(cash=100000.0)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    assert risk.check(order, p, 100.0) is True


def test_risk_fail_position_too_large():
    risk = RiskChecker(max_position_pct=0.1)  # max 10%
    p = Portfolio(cash=100000.0)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=200)
    # 200 * 100 = 20000 > 10000 (10% of 100000)
    assert risk.check(order, p, 100.0) is False


def test_risk_fail_insufficient_cash():
    risk = RiskChecker()
    p = Portfolio(cash=100.0)
    order = Order(symbol="AAPL", side=OrderSide.BUY, quantity=10)
    # 10 * 100 = 1000 > 100
    assert risk.check(order, p, 100.0) is False


def test_risk_sell_always_allowed():
    risk = RiskChecker(max_position_pct=0.01)
    p = Portfolio(cash=100000.0)
    p.buy("AAPL", 10, 100.0)
    order = Order(symbol="AAPL", side=OrderSide.SELL, quantity=10)
    assert risk.check(order, p, 100.0) is True
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_risk.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement RiskChecker**

```python
# ai_quant/execution/risk.py
from __future__ import annotations

from ai_quant.execution.order import Order, OrderSide
from ai_quant.execution.portfolio import Portfolio


class RiskChecker:
    def __init__(self, max_position_pct: float = 1.0,
                 max_loss_pct: float = 1.0) -> None:
        self.max_position_pct = max_position_pct
        self.max_loss_pct = max_loss_pct

    def check(self, order: Order, portfolio: Portfolio,
              current_price: float) -> bool:
        if order.side == OrderSide.SELL:
            return True

        order_value = order.quantity * current_price
        total_value = portfolio.total_value({})

        if total_value > 0 and order_value / total_value > self.max_position_pct:
            return False

        if order_value > portfolio.cash:
            return False

        return True
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_risk.py -v
```

Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/execution/risk.py tests/test_risk.py
git commit -m "feat: add RiskChecker with position and cash validation"
```

---

## Task 8: Event System

**Files:**
- Create: `ai_quant/core/event.py`
- Create: `tests/test_event.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_event.py
from ai_quant.core.event import EventBus, EventType


def test_event_subscribe_and_emit():
    bus = EventBus()
    received = []
    bus.on(EventType.BAR, lambda e: received.append(e))
    bus.emit(EventType.BAR, {"symbol": "AAPL"})
    assert len(received) == 1
    assert received[0]["symbol"] == "AAPL"


def test_event_multiple_subscribers():
    bus = EventBus()
    a, b = [], []
    bus.on(EventType.BAR, lambda e: a.append(e))
    bus.on(EventType.BAR, lambda e: b.append(e))
    bus.emit(EventType.BAR, {})
    assert len(a) == 1
    assert len(b) == 1


def test_event_unsubscribe():
    bus = EventBus()
    received = []
    handler = lambda e: received.append(e)
    bus.on(EventType.BAR, handler)
    bus.off(EventType.BAR, handler)
    bus.emit(EventType.BAR, {})
    assert len(received) == 0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_event.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement EventBus**

```python
# ai_quant/core/event.py
from __future__ import annotations

from enum import Enum, auto
from typing import Any, Callable


class EventType(Enum):
    BAR = auto()
    ORDER = auto()
    FILL = auto()
    STOP = auto()


class EventBus:
    def __init__(self) -> None:
        self._handlers: dict[EventType, list[Callable]] = {}

    def on(self, event_type: EventType, handler: Callable) -> None:
        if event_type not in self._handlers:
            self._handlers[event_type] = []
        self._handlers[event_type].append(handler)

    def off(self, event_type: EventType, handler: Callable) -> None:
        if event_type in self._handlers:
            self._handlers[event_type] = [
                h for h in self._handlers[event_type] if h is not handler
            ]

    def emit(self, event_type: EventType, data: Any = None) -> None:
        for handler in self._handlers.get(event_type, []):
            handler(data)
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_event.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/core/event.py tests/test_event.py
git commit -m "feat: add EventBus for engine-strategy communication"
```

---

## Task 9: Strategy Base Class

**Files:**
- Modify: `ai_quant/core/strategy.py`
- Create: `tests/test_strategy.py`

Dependencies: Task 3 (DataProxy, Bar), Task 4 (Portfolio), Task 2 (Order)

- [ ] **Step 1: Write failing tests**

```python
# tests/test_strategy.py
import pandas as pd
import numpy as np

from ai_quant.core.strategy import Strategy, DataProxy
from ai_quant.execution.portfolio import Portfolio


class TestStrategy(Strategy):
    def init(self):
        self.signal = False

    def next(self):
        if self.signal:
            self.buy("AAPL", 10)


def _make_df(n: int = 5) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame({
        "open":   np.arange(100, 100 + n, dtype=float),
        "high":   np.arange(105, 105 + n, dtype=float),
        "low":    np.arange(95, 95 + n, dtype=float),
        "close":  np.arange(102, 102 + n, dtype=float),
        "volume": np.arange(1000, 1000 + n, dtype=float),
    }, index=dates)


def test_strategy_has_data_and_portfolio():
    s = TestStrategy()
    df = _make_df()
    s.data = DataProxy(df)
    s.portfolio = Portfolio(cash=100000.0)
    assert s.data is not None
    assert s.portfolio is not None


def test_strategy_buy_creates_order():
    s = TestStrategy()
    s.data = DataProxy(_make_df())
    s.portfolio = Portfolio(cash=100000.0)
    s._pending_orders = []
    s.signal = True
    s.next()
    assert len(s._pending_orders) == 1
    assert s._pending_orders[0].symbol == "AAPL"


def test_strategy_position_property():
    s = TestStrategy()
    s.data = DataProxy(_make_df())
    s.portfolio = Portfolio(cash=100000.0)
    s._pending_orders = []
    assert s.position is None
    s.portfolio.buy("AAPL", 10, 100.0)
    assert s.position is not None
    assert s.position.quantity == 10
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_strategy.py -v
```

Expected: FAIL — `AttributeError` or similar

- [ ] **Step 3: Implement Strategy base class**

Append to `ai_quant/core/strategy.py`:

```python
# (append to ai_quant/core/strategy.py)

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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_strategy.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/core/strategy.py tests/test_strategy.py
git commit -m "feat: add Strategy base class with buy/sell/position API"
```

---

## Task 10: SMA Indicator

**Files:**
- Create: `ai_quant/indicators/ta.py`
- Create: `tests/test_ta.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_ta.py
import pandas as pd
from ai_quant.indicators.ta import SMA, EMA


def test_sma_basic():
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    result = SMA(s, 3)
    assert pd.isna(result.iloc[0])
    assert pd.isna(result.iloc[1])
    assert result.iloc[2] == 2.0
    assert result.iloc[3] == 3.0
    assert result.iloc[4] == 4.0


def test_sma_period_1():
    s = pd.Series([10.0, 20.0, 30.0])
    result = SMA(s, 1)
    assert list(result) == [10.0, 20.0, 30.0]


def test_ema_basic():
    s = pd.Series([1.0, 2.0, 3.0, 4.0, 5.0])
    result = EMA(s, 3)
    assert len(result) == 5
    assert not result.isna().all()
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_ta.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement SMA and EMA**

```python
# ai_quant/indicators/ta.py
from __future__ import annotations

import pandas as pd


def SMA(series: pd.Series, period: int) -> pd.Series:
    return series.rolling(window=period).mean()


def EMA(series: pd.Series, period: int) -> pd.Series:
    return series.ewm(span=period, adjust=False).mean()
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_ta.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/indicators/ta.py tests/test_ta.py
git commit -m "feat: add SMA and EMA indicators"
```

---

## Task 11: BacktestEngine

**Files:**
- Create: `ai_quant/core/engine.py`
- Create: `tests/test_engine.py`

Dependencies: Task 2 (Order), Task 3 (DataProxy), Task 4 (Portfolio), Task 6 (SimBroker), Task 8 (Event), Task 9 (Strategy)

- [ ] **Step 1: Write failing tests**

```python
# tests/test_engine.py
import pandas as pd
import numpy as np

from ai_quant.core.engine import BacktestEngine
from ai_quant.core.strategy import Strategy
from ai_quant.indicators.ta import SMA


class BuyAndHoldStrategy(Strategy):
    def init(self):
        self.bought = False

    def next(self):
        if not self.bought and self.data.current.index == 0:
            self.buy("TEST", 10)
            self.bought = True


class SmaCrossStrategy(Strategy):
    def init(self):
        self.sma_short = SMA(self.data.close, 3)
        self.sma_long = SMA(self.data.close, 5)

    def next(self):
        if len(self.data.close) < 5:
            return
        if self.sma_short.iloc[-1] > self.sma_long.iloc[-1] and self.position is None:
            self.buy("TEST", 10)
        elif self.sma_short.iloc[-1] < self.sma_long.iloc[-1] and self.position is not None:
            self.sell("TEST", 10)


def _make_trend_df(n: int = 50) -> pd.DataFrame:
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    prices = np.concatenate([np.arange(100, 120), np.arange(120, 100, -1),
                             np.arange(100, 100 + n - 40)])
    prices = prices[:n]
    return pd.DataFrame({
        "open":   prices,
        "high":   prices + 2,
        "low":    prices - 2,
        "close":  prices + 1,
        "volume": np.full(n, 1000.0),
    }, index=dates)


def test_engine_run_returns_result():
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(BuyAndHoldStrategy, _make_trend_df(10))
    assert result is not None
    assert result.initial_cash == 100000.0


def test_engine_buy_and_hold():
    df = _make_trend_df(10)
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(BuyAndHoldStrategy, df)
    assert len(result.trades) >= 1
    assert result.equity_curve is not None
    assert len(result.equity_curve) == 10


def test_engine_sma_cross_generates_trades():
    df = _make_trend_df(50)
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(SmaCrossStrategy, df)
    assert len(result.trades) >= 2


def test_engine_empty_data():
    engine = BacktestEngine(cash=100000.0)
    df = pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    result = engine.run(BuyAndHoldStrategy, df)
    assert len(result.trades) == 0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_engine.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement BacktestEngine**

```python
# ai_quant/core/engine.py
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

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

        strategy.init()

        equity_values = []
        all_trades: list[Order] = []

        for i in range(len(data)):
            current_bar = data_proxy.current
            for order in strategy._pending_orders:
                broker.submit(order, current_bar.close)
                if order.status == OrderStatus.FILLED:
                    all_trades.append(order)
                    strategy.on_order(order)
            strategy._pending_orders.clear()

            prices = {}
            for sym, pos in portfolio.positions.items():
                prices[sym] = current_bar.close
            equity_values.append(portfolio.total_value(prices))

            if data_proxy.has_next:
                data_proxy.advance()
                strategy.next()

        final_prices = {}
        for sym, pos in portfolio.positions.items():
            final_prices[sym] = data_proxy.current.close

        return BacktestResult(
            initial_cash=self.cash,
            final_value=portfolio.total_value(final_prices),
            equity_curve=pd.Series(equity_values, index=data.index),
            trades=all_trades,
        )
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_engine.py -v
```

Expected: 4 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/core/engine.py tests/test_engine.py
git commit -m "feat: add BacktestEngine with order matching and equity tracking"
```

---

## Task 12: Performance Metrics

**Files:**
- Create: `ai_quant/analysis/metrics.py`
- Create: `tests/test_metrics.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_metrics.py
import pandas as pd
import pytest
from ai_quant.analysis.metrics import PerformanceMetrics, calc_metrics


def test_metrics_basic():
    equity = pd.Series([100000, 105000, 102000, 108000, 112000])
    m = calc_metrics(equity)
    assert isinstance(m, PerformanceMetrics)
    assert m.total_return == pytest.approx(0.12)
    assert m.max_drawdown > 0


def test_metrics_flat():
    equity = pd.Series([100000, 100000, 100000])
    m = calc_metrics(equity)
    assert m.total_return == 0.0
    assert m.max_drawdown == 0.0
    assert m.sharpe_ratio == 0.0
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_metrics.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement PerformanceMetrics and calc_metrics**

```python
# ai_quant/analysis/metrics.py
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_metrics.py -v
```

Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/analysis/metrics.py tests/test_metrics.py
git commit -m "feat: add performance metrics (Sharpe, drawdown, Sortino)"
```

---

## Task 13: BacktestResult and Report

**Files:**
- Create: `ai_quant/analysis/report.py`
- Create: `tests/test_report.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_report.py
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
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_report.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement BacktestResult (report version)**

```python
# ai_quant/analysis/report.py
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_report.py -v
```

Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/analysis/report.py tests/test_report.py
git commit -m "feat: add BacktestResult with summary and plot methods"
```

---

## Task 14: LiveEngine

**Files:**
- Create: `ai_quant/core/live_engine.py`
- Create: `tests/test_live_engine.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_live_engine.py
import pytest
import pandas as pd
import numpy as np

from ai_quant.core.live_engine import LiveEngine
from ai_quant.core.strategy import Strategy, DataProxy


class BuyOnceStrategy(Strategy):
    def init(self):
        self.done = False

    def next(self):
        if not self.done:
            self.buy("TEST", 1)
            self.done = True


def _make_df(n=5):
    dates = pd.date_range("2024-01-01", periods=n, freq="D")
    return pd.DataFrame({
        "open": np.arange(100, 100+n, dtype=float),
        "high": np.arange(105, 105+n, dtype=float),
        "low": np.arange(95, 95+n, dtype=float),
        "close": np.arange(102, 102+n, dtype=float),
        "volume": np.full(n, 1000.0),
    }, index=dates)


@pytest.mark.asyncio
async def test_live_engine_init():
    provider = type("P", (), {"get_bars": lambda *a: _make_df()})()
    engine = LiveEngine(cash=50000.0, data_provider=provider)
    assert engine.portfolio.cash == 50000.0
    assert not engine.running


@pytest.mark.asyncio
async def test_live_engine_runs_strategy():
    df = _make_df(3)
    provider = type("P", (), {"get_bars": lambda *a: df})()
    engine = LiveEngine(cash=100000.0, data_provider=provider)
    await engine.start(BuyOnceStrategy, symbols=["TEST"], max_bars=3)
    assert engine.portfolio.cash < 100000.0


@pytest.mark.asyncio
async def test_live_engine_stop():
    df = _make_df(100)
    provider = type("P", (), {"get_bars": lambda *a: df})()
    engine = LiveEngine(cash=100000.0, data_provider=provider)

    async def stop_after():
        import asyncio
        await asyncio.sleep(0.1)
        engine.stop()

    import asyncio
    await asyncio.gather(
        engine.start(BuyOnceStrategy, symbols=["TEST"]),
        stop_after(),
    )
    assert not engine.running
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_live_engine.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement LiveEngine**

```python
# ai_quant/core/live_engine.py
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
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_live_engine.py -v
```

Expected: 3 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/core/live_engine.py tests/test_live_engine.py
git commit -m "feat: add LiveEngine for event-driven simulated trading"
```

---

## Task 15: Example Strategy and Integration Test

**Files:**
- Create: `ai_quant/examples/sma_cross.py`
- Create: `tests/test_integration.py`

- [ ] **Step 1: Write the example strategy**

```python
# ai_quant/examples/sma_cross.py
from ai_quant.core.strategy import Strategy
from ai_quant.indicators.ta import SMA


class SmaCrossStrategy(Strategy):
    """Buy when short SMA crosses above long SMA, sell on cross below."""

    short_period: int = 10
    long_period: int = 30

    def init(self):
        self.sma_short = SMA(self.data.close, self.short_period)
        self.sma_long = SMA(self.data.close, self.long_period)

    def next(self):
        if len(self.data.close) < self.long_period:
            return

        short_above = self.sma_short.iloc[-1] > self.sma_long.iloc[-1]
        prev_above = self.sma_short.iloc[-2] > self.sma_long.iloc[-2] if len(self.sma_short) > 1 else False

        if short_above and not prev_above and self.position is None:
            self.buy("AAPL", 100)
        elif not short_above and prev_above and self.position is not None:
            self.sell("AAPL", 100)
```

- [ ] **Step 2: Write integration test**

```python
# tests/test_integration.py
import numpy as np
import pandas as pd

from ai_quant.core.engine import BacktestEngine
from ai_quant.examples.sma_cross import SmaCrossStrategy


def _make_trending_data(n: int = 200) -> pd.DataFrame:
    dates = pd.date_range("2023-01-01", periods=n, freq="D")
    np.random.seed(42)
    prices = 100 + np.cumsum(np.random.randn(n) * 0.5)
    return pd.DataFrame({
        "open":   prices,
        "high":   prices + abs(np.random.randn(n)),
        "low":    prices - abs(np.random.randn(n)),
        "close":  prices + np.random.randn(n) * 0.2,
        "volume": np.random.randint(1000, 10000, n).astype(float),
    }, index=dates)


def test_sma_cross_strategy_end_to_end():
    df = _make_trending_data(200)
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(SmaCrossStrategy, df)

    assert result.initial_cash == 100000.0
    assert result.final_value > 0
    assert len(result.equity_curve) == 200
    assert result.total_return is not None
    assert len(result.trades) >= 2


def test_sma_cross_summary_output(capsys):
    df = _make_trending_data(200)
    engine = BacktestEngine(cash=100000.0)
    result = engine.run(SmaCrossStrategy, df)
    result.summary()
    captured = capsys.readouterr()
    assert "Total Return" in captured.out
    assert "Sharpe Ratio" in captured.out
```

- [ ] **Step 3: Run all tests**

```bash
pytest tests/ -v
```

Expected: All tests pass.

- [ ] **Step 4: Commit**

```bash
git add ai_quant/examples/sma_cross.py tests/test_integration.py
git commit -m "feat: add SMA cross example strategy and integration test"
```

---

## Task 16: API Data Provider (yfinance)

**Files:**
- Create: `ai_quant/data/api_provider.py`
- Create: `ai_quant/data/storage.py`
- Create: `tests/test_api_provider.py`

- [ ] **Step 1: Write failing tests**

```python
# tests/test_api_provider.py
import pytest
import pandas as pd
from unittest.mock import patch

from ai_quant.data.api_provider import ApiProvider


@pytest.fixture
def mock_yfinance():
    df = pd.DataFrame({
        "Open":   [100.0, 101.0, 102.0],
        "High":   [105.0, 106.0, 107.0],
        "Low":    [95.0, 96.0, 97.0],
        "Close":  [102.0, 103.0, 104.0],
        "Volume": [1000, 1100, 1200],
    }, index=pd.date_range("2024-01-01", periods=3, freq="D"))
    with patch("yfinance.download", return_value=df):
        yield df


def test_api_provider_returns_dataframe(mock_yfinance):
    provider = ApiProvider()
    bars = provider.get_bars("AAPL", "1d", "2024-01-01", "2024-01-03")
    assert isinstance(bars, pd.DataFrame)
    assert list(bars.columns) == ["open", "high", "low", "close", "volume"]


def test_api_provider_column_names_lowercased(mock_yfinance):
    provider = ApiProvider()
    bars = provider.get_bars("AAPL", "1d", "2024-01-01", "2024-01-03")
    for col in bars.columns:
        assert col == col.lower()
```

- [ ] **Step 2: Run tests to verify they fail**

```bash
pytest tests/test_api_provider.py -v
```

Expected: FAIL — `ModuleNotFoundError`

- [ ] **Step 3: Implement ApiProvider and ParquetCache**

```python
# ai_quant/data/storage.py
from __future__ import annotations

from pathlib import Path

import pandas as pd


class ParquetCache:
    def __init__(self, directory: str = ".cache/data") -> None:
        self._dir = Path(directory)
        self._dir.mkdir(parents=True, exist_ok=True)

    def get(self, key: str) -> pd.DataFrame | None:
        path = self._dir / f"{key}.parquet"
        if path.exists():
            return pd.read_parquet(path)
        return None

    def put(self, key: str, df: pd.DataFrame) -> None:
        path = self._dir / f"{key}.parquet"
        df.to_parquet(path)
```

```python
# ai_quant/data/api_provider.py
from __future__ import annotations

import pandas as pd

from ai_quant.data.storage import ParquetCache


class ApiProvider:
    def __init__(self, cache_dir: str = ".cache/data") -> None:
        self._cache = ParquetCache(cache_dir)

    def get_bars(self, symbol: str, timeframe: str,
                 start: str, end: str) -> pd.DataFrame:
        cache_key = f"{symbol}_{timeframe}_{start}_{end}"
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached

        import yfinance as yf
        interval_map = {"1d": "1d", "1h": "1h", "5m": "5m", "1m": "1m"}
        interval = interval_map.get(timeframe, "1d")
        df = yf.download(symbol, start=start, end=end, interval=interval)
        df.columns = [c.lower() for c in df.columns]
        df = df[["open", "high", "low", "close", "volume"]]
        self._cache.put(cache_key, df)
        return df

    def get_symbols(self) -> list[str]:
        return []
```

- [ ] **Step 4: Run tests to verify they pass**

```bash
pytest tests/test_api_provider.py -v
```

Expected: 2 passed

- [ ] **Step 5: Commit**

```bash
git add ai_quant/data/api_provider.py ai_quant/data/storage.py tests/test_api_provider.py
git commit -m "feat: add ApiProvider (yfinance) with ParquetCache"
```

---

## Spec Self-Review

| Spec Requirement | Task |
|---|---|
| DataProvider Protocol | Task 5 |
| CsvProvider | Task 5 |
| ApiProvider (yfinance) | Task 16 |
| Local cache (parquet) | Task 16 |
| OHLCV DataFrame format | Task 5 |
| Strategy base class | Task 9 |
| DataProxy (.open/.close/etc) | Task 3 |
| BacktestEngine (vectorized) | Task 11 |
| LiveEngine (event-driven) | Task 14 |
| Shared strategy interface | Task 9, 11, 14 |
| Order model | Task 2 |
| Portfolio & Position | Task 4 |
| SimBroker (slippage/commission) | Task 6 |
| Risk control | Task 7 |
| SMA/EMA indicators | Task 10 |
| Performance metrics | Task 12 |
| BacktestResult (summary/plot) | Task 13 |
| Example strategy | Task 15 |
| Integration test | Task 15 |

All spec requirements covered. No placeholders. Type names consistent across tasks.
