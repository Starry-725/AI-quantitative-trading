# CLAUDE.md

本文件为 Claude Code (claude.ai/code) 在本仓库中工作时提供指引。

## 常用命令

```bash
# 安装（可编辑模式，含开发依赖）
pip install -e ".[dev]"

# 运行全部测试
python -m pytest tests/ -v

# 运行单个测试文件
python -m pytest tests/test_engine.py -v

# 运行单个测试
python -m pytest tests/test_engine.py::test_engine_buy_and_hold -v
```

## 架构

五层量化交易平台。策略只需编写一次，即可在回测和模拟交易模式下运行，无需修改代码。

```
策略层  →  引擎层  →  数据层
             ↓
         执行层
             ↓
         分析层
```

### 回测数据流

`BacktestEngine.run()` 创建 `DataProxy`、`Portfolio`、`SimBroker`，注入到 `Strategy` 中，然后逐 K 线迭代。每次迭代：调用 `strategy.next()` → 通过经纪商处理待成交订单 → 记录权益 → 推进数据指针。

### 核心设计决策

**策略注入模式。** 引擎在调用 `init()` 之前设置 `strategy.data` 和 `strategy.portfolio`。策略不导入引擎或经纪商代码。

**订单延迟执行。** `strategy.buy()`/`sell()` 将 `Order` 对象追加到 `_pending_orders` 列表。引擎在同一根 K 线迭代中处理它们。这将信号生成与执行分离。

**防未来数据泄露。** `DataProxy.close`（及其他序列属性）只返回到当前 `_pos` 的数据，策略无法意外访问未来的 K 线。

**基于 Protocol 的数据层。** `DataProvider` 使用 `typing.Protocol` — 任何具有匹配方法签名的类都无需继承即可满足接口。

### 引擎循环顺序

引擎在当前位置调用 `strategy.next()`，然后处理订单，然后推进指针。在 `init()` 期间，DataProxy 临时跳转到最后一根 K 线，以便指标（SMA、EMA）可以在完整历史数据上计算。

## 已知限制

- `Strategy.position` 硬编码为标的 `"AAPL"` — 多标的策略需修改
- `SimBroker` 会排队限价单，但不会在后续价格变动中撮合成交
- `RiskChecker.check()` 使用 `order.side.value == 2`（整数比较）而非 `OrderSide.SELL`（枚举比较）
- `BacktestResult` 在 `engine.py`（运行时使用）和 `analysis/report.py`（含 `plot()`/`plot_drawdown()`）中重复存在
- `calc_metrics()` 中 `win_rate`、`profit_factor`、`trade_count`、`avg_holding_bars` 暂为零值占位

## 技术栈

Python 3.11+、pandas、numpy、matplotlib、yfinance、pytest、pytest-asyncio
