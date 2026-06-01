# AI-Quantitative-Trading

五层量化交易平台。策略只需编写一次，即可在回测和模拟交易模式下运行，无需修改代码。

## 技术栈

Python 3.11+、pandas、numpy、matplotlib、yfinance、pytest、pytest-asyncio

## 安装

```bash
pip install -e ".[dev]"
```

## 运行测试

```bash
# 运行全部测试
python -m pytest tests/ -v

# 运行单个测试文件
python -m pytest tests/test_engine.py -v

# 运行单个测试
python -m pytest tests/test_engine.py::test_engine_buy_and_hold -v
```

## 运行回测示例

```bash
python run_backtest.py
```

## 目录结构

```
ai_quant/
├── core/                  # 核心层
│   ├── strategy.py        # Strategy 基类、DataProxy、Bar
│   ├── engine.py          # BacktestEngine（回测引擎）
│   ├── live_engine.py     # LiveEngine（模拟实盘引擎）
│   └── event.py           # EventBus（事件总线）
├── data/                  # 数据层
│   ├── provider.py        # DataProvider Protocol（接口定义）
│   ├── csv_provider.py    # CsvProvider（读取 CSV 文件）
│   ├── api_provider.py    # ApiProvider（yfinance 在线获取）
│   └── storage.py         # ParquetCache（Parquet 磁盘缓存）
├── execution/             # 执行层
│   ├── order.py           # Order / OrderSide / OrderType / OrderStatus
│   ├── portfolio.py       # Position / Portfolio（持仓 + 现金管理）
│   ├── broker.py          # SimBroker（模拟经纪商，滑点 + 手续费）
│   └── risk.py            # RiskChecker（下单前风控）
├── indicators/            # 指标层
│   └── ta.py              # SMA、EMA
├── analysis/              # 分析层
│   ├── metrics.py         # calc_metrics()（Sharpe、Sortino、最大回撤）
│   └── report.py          # BacktestResult（权益曲线图、回撤图）
└── examples/              # 策略示例
    └── sma_cross.py       # SMA 均线交叉策略
```

## 五层架构

### 1. 策略层（`ai_quant/examples/`）

策略继承 `Strategy`，实现 `init()` 和 `next()` 两个方法：

- `init()`：在回测开始前调用一次，可访问完整历史数据计算指标
- `next()`：每根 K 线调用一次，读取当前数据并生成买卖信号

策略通过 `self.data` 读取行情，`self.buy()` / `self.sell()` 下单，不依赖引擎或经纪商代码。

### 2. 引擎层（`ai_quant/core/`）

| 类 | 文件 | 说明 |
|---|---|---|
| `BacktestEngine` | `engine.py` | 回测引擎，逐 K 线同步循环 |
| `LiveEngine` | `live_engine.py` | 模拟实盘引擎，async 异步循环 |

引擎职责：创建 DataProxy / Portfolio / Broker → 注入策略 → 逐 bar 调用 `strategy.next()` → 处理订单 → 记录权益。

### 3. 数据层（`ai_quant/data/`）

| 类 | 文件 | 说明 |
|---|---|---|
| `DataProvider` | `provider.py` | Protocol 接口，定义 `get_bars()` 和 `get_symbols()` |
| `CsvProvider` | `csv_provider.py` | 从 CSV 文件读取数据 |
| `ApiProvider` | `api_provider.py` | 通过 yfinance 在线获取数据 |
| `ParquetCache` | `storage.py` | Parquet 格式磁盘缓存 |

核心是 `DataProxy`（在 `core/strategy.py` 中），它包装 DataFrame，每次只暴露到当前 bar 的数据，防止未来数据泄露。

### 4. 执行层（`ai_quant/execution/`）

| 类 | 文件 | 说明 |
|---|---|---|
| `Order` | `order.py` | 订单模型，支持 MARKET / LIMIT 类型 |
| `Position` | `portfolio.py` | 单个持仓，跟踪数量和平均成本 |
| `Portfolio` | `portfolio.py` | 组合管理，持有现金和多个持仓 |
| `SimBroker` | `broker.py` | 模拟经纪商，处理滑点和手续费 |
| `RiskChecker` | `risk.py` | 下单前风控，检查仓位比例和现金充足性 |

### 5. 分析层（`ai_quant/analysis/`）

| 类/函数 | 文件 | 说明 |
|---|---|---|
| `calc_metrics()` | `metrics.py` | 计算 Sharpe、Sortino、最大回撤、年化收益等 |
| `BacktestResult` | `report.py` | 生成权益曲线图和回撤图 |

## 回测数据流

```
策略 init()（完整数据计算指标）
    ↓
逐 bar 循环：
  strategy.next()          ← 策略读当前 bar 数据，生成买卖信号
      ↓
  broker.submit(order)     ← 执行层：风控 → 滑点 → 更新持仓
      ↓
  记录权益曲线
      ↓
  data_proxy.advance()     ← 推进到下一根 K 线
    ↓
循环结束 → Analysis 层生成报告和图表
```

## 核心设计决策

**策略注入模式。** 引擎在调用 `init()` 之前设置 `strategy.data` 和 `strategy.portfolio`。策略不导入引擎或经纪商代码，因此同一策略可在回测和模拟实盘中通用。

**订单延迟执行。** `strategy.buy()` / `sell()` 将 `Order` 对象追加到 `_pending_orders` 列表。引擎在同一根 K 线迭代中处理它们，将信号生成与执行分离。

**防未来数据泄露。** `DataProxy.close`（及其他序列属性）只返回到当前 `_pos` 的数据，策略无法意外访问未来的 K 线。

**基于 Protocol 的数据层。** `DataProvider` 使用 `typing.Protocol`，任何具有匹配方法签名的类都无需继承即可满足接口。

## 编写自定义策略

```python
from ai_quant.core.strategy import Strategy
from ai_quant.indicators.ta import SMA

class MyStrategy(Strategy):
    def init(self):
        self.sma_short = SMA(self.data.close, 10)
        self.sma_long = SMA(self.data.close, 30)

    def next(self):
        if self.sma_short[-1] > self.sma_long[-1] and not self.position:
            self.buy("AAPL", 100)
        elif self.sma_short[-1] < self.sma_long[-1] and self.position:
            self.sell("AAPL", 100)
```

## 已知限制

- `Strategy.position` 硬编码为标的 `"AAPL"`，多标的策略需修改
- `SimBroker` 会排队限价单，但不会在后续价格变动中撮合成交
- `RiskChecker.check()` 使用整数比较而非枚举比较
- `BacktestResult` 在 `engine.py` 和 `analysis/report.py` 中重复存在
- `calc_metrics()` 中 `win_rate`、`profit_factor`、`trade_count`、`avg_holding_bars` 暂为零值占位
