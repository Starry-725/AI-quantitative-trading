# Quantitative Trading Platform Design

## Overview

A Python-based quantitative trading platform supporting backtesting (vectorized) and simulated trading (event-driven), with shared strategy logic. K-line data as primary, architecture extensible to tick data.

## Goals

- Unified strategy interface: same code runs in backtest and live simulation
- Modular, layered architecture with clean interfaces between components
- Pluggable data sources (CSV, API, database-ready)
- Lightweight risk management and portfolio tracking

## Architecture

Five-layer architecture:

```
Strategy Layer  →  Engine Layer  →  Data Layer
                      ↓
                 Execution Layer (sim/live)
                      ↓
                 Analysis Layer
```

## Project Structure

```
ai_quant/
├── core/                  # Core engine
│   ├── engine.py          # Backtest engine (vectorized)
│   ├── live_engine.py     # Simulation engine (event-driven)
│   ├── event.py           # Event system
│   └── strategy.py        # Strategy base class
├── data/                  # Data layer
│   ├── provider.py        # Data source abstract interface
│   ├── csv_provider.py    # CSV data source
│   ├── api_provider.py    # Online API data source
│   └── storage.py         # Local data cache (parquet)
├── execution/             # Execution layer
│   ├── order.py           # Order model
│   ├── portfolio.py       # Position and capital management
│   ├── broker.py          # Simulated broker
│   └── risk.py            # Risk control rules
├── indicators/            # Technical indicator library
│   └── ta.py              # Common indicators wrapper
├── analysis/              # Analysis and visualization
│   ├── metrics.py         # Performance metrics (Sharpe, drawdown, etc.)
│   └── report.py          # Backtest report generation
├── utils/                 # Utilities
│   └── config.py          # Configuration management
├── examples/              # Example strategies
├── tests/                 # Tests
└── pyproject.toml
```

## Data Layer

### DataProvider Interface

```python
class DataProvider(Protocol):
    def get_bars(self, symbol: str, timeframe: str,
                 start: datetime, end: datetime) -> pd.DataFrame:
        """Return OHLCV data. Columns: open, high, low, close, volume.
           Index: DatetimeIndex."""
        ...

    def get_symbols(self) -> list[str]:
        """Return available symbols."""
        ...
```

### Key Decisions

- Return format: `pd.DataFrame` with fixed columns (`open, high, low, close, volume`), `DatetimeIndex`
- Timeframe strings: `"1m"`, `"5m"`, `"15m"`, `"1h"`, `"1d"`
- Pluggable sources: `CsvProvider` (local files), `ApiProvider` (yfinance/tushare), future database source
- Local caching: fetch once, store as parquet, avoid redundant requests

### Tick Extension

- `DataProvider` interface unchanged, `timeframe` parameter supports `"tick"`
- Storage: parquet partitioned by date
- Backtest engine iterator is generic, tick is just higher-frequency data

## Engine Layer

### Strategy Base Class

```python
class Strategy:
    data: DataProxy       # Set by engine before init(). Provides .open, .high, .low, .close, .volume
    portfolio: Portfolio   # Current positions and capital

    def init(self) -> None:
        """Initialize indicators and parameters. Called once before backtest/simulation."""

    def next(self) -> None:
        """Called on each new bar. Core trading logic goes here."""

    def buy(self, symbol=None, quantity=None): ...
    def sell(self, symbol=None, quantity=None): ...

    def on_order(self, order: Order) -> None:
        """Order status change callback (filled, cancelled, etc.)."""
```

The engine sets `strategy.data` and `strategy.portfolio` before calling `init()`. Strategies access price data via `self.data.close`, `self.data.open`, etc.

### Backtest Engine (Vectorized)

```python
class BacktestEngine:
    def run(self, strategy: Strategy, data: pd.DataFrame) -> BacktestResult:
        1. Set strategy.data = DataProxy(data)
        2. Call strategy.init()
        3. Iterate DataFrame row by row, advance data pointer
        4. Call strategy.next() for each row
        5. Collect all orders, match with historical prices
        6. Return BacktestResult (performance metrics + trade log)
```

Order matching: fill at next bar's open price, with slippage simulation.

### Simulation Engine (Event-Driven)

```python
class LiveEngine:
    async def start(self, strategy: Strategy, symbols: list[str]):
        1. Set strategy.data = LiveDataProxy(symbols)
        2. Call strategy.init()
        3. Subscribe to real-time data source (WebSocket polling)
        4. On new bar → advance data pointer → call strategy.next()
        5. Submit orders to Broker for simulated execution
        6. Run continuously until manually stopped
```

### Engine Comparison

| Aspect | Backtest Engine | Simulation Engine |
|--------|----------------|-------------------|
| Data | Historical DataFrame | Real-time push |
| Execution | Synchronous, sequential | Asynchronous, event loop |
| Matching | Next bar open price | Real-time price |
| Speed | Fast (accelerable) | Real-time |

Shared components: `Strategy`, `Portfolio`, `Order`, matching logic.

## Execution Layer

### Order Model

```python
@dataclass
class Order:
    symbol: str
    side: OrderSide       # BUY / SELL
    quantity: float
    order_type: OrderType # MARKET / LIMIT
    price: float | None   # Price for LIMIT orders
    status: OrderStatus   # PENDING → FILLED / CANCELLED
    fill_price: float | None
    fill_time: datetime | None
```

### Portfolio

```python
class Portfolio:
    cash: float                          # Available cash
    positions: dict[str, Position]       # Position per symbol

    def buy(self, symbol, quantity, price): ...
    def sell(self, symbol, quantity, price): ...
    def total_value(self, prices) -> float:  # Total = cash + market value
    def returns(self) -> pd.Series:          # Return curve
```

`Position` tracks quantity, average cost, unrealized P&L per symbol.

### SimBroker (Simulated Broker)

```python
class SimBroker:
    def submit(self, order: Order) -> Order: ...
    def cancel(self, order_id: str) -> bool: ...
```

Matching rules:
- Market orders: fill at current bar's close (or next bar's open)
- Limit orders: fill when price is touched
- Slippage simulation: fixed ratio offset (e.g., 0.1%)
- Commission: fixed ratio of trade value

### Risk Control (MVP)

Lightweight rules in `Broker.submit()`:

- Max position ratio: single symbol cannot exceed N% of total capital
- Max loss: reject new orders if single trade loss exceeds N%
- Capital check: verify sufficient cash before order submission

## Analysis Layer

### Performance Metrics (`analysis/metrics.py`)

- Total return / Annualized return
- Max drawdown (amount + percentage)
- Sharpe ratio / Sortino ratio
- Win rate / Profit-loss ratio
- Trade count / Average holding time

### Backtest Report (`analysis/report.py`)

- Return curve (strategy vs benchmark)
- Drawdown curve
- Monthly return heatmap
- Trade detail table

Generated with matplotlib or plotly, output as HTML or display directly.

## Usage Example

```python
# 1. Prepare data
from ai_quant.data import CsvProvider
data = CsvProvider("./data")
bars = data.get_bars("AAPL", "1d", "2020-01-01", "2024-12-31")

# 2. Write strategy
from ai_quant.core import Strategy

class MyStrategy(Strategy):
    def init(self):
        self.sma20 = SMA(self.data.close, 20)
        self.sma50 = SMA(self.data.close, 50)

    def next(self):
        if self.sma20 > self.sma50 and not self.position:
            self.buy()
        elif self.sma20 < self.sma50 and self.position:
            self.sell()

# 3. Backtest
from ai_quant.core import BacktestEngine
engine = BacktestEngine(cash=100000)
result = engine.run(MyStrategy, bars)

# 4. View results
result.plot()       # Return curve
result.summary()    # Performance summary
result.trades()     # Trade details

# 5. Simulated trading (same strategy, zero code changes)
from ai_quant.core import LiveEngine
live = LiveEngine(cash=100000)
live.start(MyStrategy, symbols=["AAPL", "GOOGL"])
```

## Tech Stack

- Python 3.11+
- pandas / numpy: data manipulation and computation
- matplotlib / plotly: visualization
- yfinance or tushare: market data API
- pytest: testing
- pyproject.toml: project configuration

## Future Extensions

- Real trading: add `LiveBroker` implementing broker interface
- Tick data: extend `DataProvider` with `"tick"` timeframe
- Database storage: add `DbProvider` (SQLite/PostgreSQL)
- Multi-strategy: strategy portfolio with capital allocation
- Web dashboard: real-time monitoring UI
