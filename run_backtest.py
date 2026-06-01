"""运行 SMA 交叉策略回测"""

import numpy as np
import pandas as pd
from pathlib import Path

from ai_quant.core.engine import BacktestEngine
from ai_quant.analysis.report import BacktestResult as ReportResult
from ai_quant.examples.sma_cross import SmaCrossStrategy

# 1. 生成示例数据（带趋势的随机游走）
print("正在生成示例数据...")
np.random.seed(42)
n = 500  # 500 个交易日
dates = pd.date_range("2022-01-01", periods=n, freq="B")
prices = 150 + np.cumsum(np.random.randn(n) * 1.5)  # 起始价 150
bars = pd.DataFrame({
    "open":   prices + np.random.randn(n) * 0.5,
    "high":   prices + abs(np.random.randn(n)) * 2,
    "low":    prices - abs(np.random.randn(n)) * 2,
    "close":  prices + np.random.randn(n) * 0.3,
    "volume": np.random.randint(50000000, 100000000, n).astype(float),
}, index=dates)

# 保存到 CSV 供后续使用
data_dir = Path("data")
data_dir.mkdir(exist_ok=True)
bars.to_csv(data_dir / "AAPL_1d.csv")
print(f"生成 {len(bars)} 根 K 线，保存到 data/AAPL_1d.csv")

# 2. 运行回测
engine = BacktestEngine(cash=100000.0, slippage=0.001, commission=0.001)
engine_result = engine.run(SmaCrossStrategy, bars)

# 转换为带图表功能的 BacktestResult
result = ReportResult(
    initial_cash=engine_result.initial_cash,
    final_value=engine_result.final_value,
    equity_curve=engine_result.equity_curve,
    trades=engine_result.trades,
)

# 3. 输出绩效摘要
print("\n===== 回测结果 =====")
result.summary()

# 4. 输出交易明细
print(f"\n===== 交易明细 ({len(result.trades)} 笔) =====")
for i, trade in enumerate(result.trades):
    side = "买入" if trade.side.value == 1 else "卖出"
    print(f"  [{i+1}] {side} {trade.symbol} x{trade.quantity} @ {trade.fill_price:.2f}")

# 5. 绘制图表并保存
print("\n正在绘制图表...")
import matplotlib
matplotlib.use("Agg")  # 非交互后端，不弹窗
result.plot()
import matplotlib.pyplot as plt
plt.savefig("equity_curve.png", dpi=150, bbox_inches="tight")
print("收益曲线已保存到 equity_curve.png")

result.plot_drawdown()
plt.savefig("drawdown.png", dpi=150, bbox_inches="tight")
print("回撤曲线已保存到 drawdown.png")
