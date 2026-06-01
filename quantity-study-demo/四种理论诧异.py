import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize
import pandas as pd

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

print("=== 金融四大理论：从决策到定价 ===")
print("用Python代码可视化每个理论的核心概念\\n")

# ============ 1. 预期效用理论（EUT）============
print("1. 预期效用理论（EUT）")
print("假设：投资者的效用函数固定，最大化预期效用")

# 效用函数示例：CRRA效用函数（相对风险厌恶）
def utility_function(wealth, gamma=2):
    """CRRA效用函数：U(W) = (W^(1-γ) - 1)/(1-γ)"""
    if gamma == 1:
        return np.log(wealth)
    else:
        return (wealth**(1-gamma) - 1) / (1-gamma)

# 不同财富水平的效用
wealth_levels = np.linspace(0.1, 5, 100)

plt.figure(figsize=(15, 10))

# 子图1：EUT效用函数
plt.subplot(2, 2, 1)
for gamma in [0.5, 1.0, 2.0, 5.0]:
    utils = utility_function(wealth_levels, gamma)
    plt.plot(wealth_levels, utils, linewidth=2, label=f'γ={gamma} (风险厌恶程度)')

plt.xlabel('财富水平 (W)', fontsize=12)
plt.ylabel('效用水平 U(W)', fontsize=12)
plt.title('预期效用理论（EUT）\\n不同风险厌恶程度的效用函数', fontsize=14)
plt.legend()
plt.grid(True, alpha=0.3)

# 预期效用计算示例
print("\\n   预期效用计算示例：")
print("   赌局A：50%概率获得100元，50%概率获得0元")
print("   赌局B：100%确定获得50元")
gamma = 2.0
EU_A = 0.5 * utility_function(100, gamma) + 0.5 * utility_function(0+0.01, gamma)
EU_B = utility_function(50, gamma)
print(f"   γ={gamma}时：EUT(A)={EU_A:.2f}, EUT(B)={EU_B:.2f}")
print(f"   风险厌恶投资者会选择赌局{'A' if EU_A > EU_B else 'B'}")

# ============ 2. 均值-方差投资组合理论（MVP）============
print("\\n" + "="*50)
print("2. 均值-方差投资组合理论（MVP）")
print("假设：投资者只关心预期收益（均值）和风险（方差）")

# 生成三种资产
np.random.seed(42)
n_assets = 3
asset_names = ['成长股', '价值股', '债券']
returns = np.array([0.12, 0.08, 0.04])  # 预期收益
risks = np.array([0.25, 0.15, 0.05])     # 风险（标准差）

# 相关性矩阵
corr_matrix = np.array([
    [1.0, 0.3, 0.1],
    [0.3, 1.0, 0.2],
    [0.1, 0.2, 1.0]
])

# 协方差矩阵
cov_matrix = np.outer(risks, risks) * corr_matrix

# 生成随机投资组合
n_portfolios = 5000
portfolio_returns = []
portfolio_risks = []
portfolio_sharpes = []

for _ in range(n_portfolios):
    weights = np.random.dirichlet(np.ones(n_assets))  # 权重和为1
    port_return = np.dot(weights, returns)
    port_risk = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    sharpe = port_return / port_risk  # 简化：假设无风险利率为0

    portfolio_returns.append(port_return)
    portfolio_risks.append(port_risk)
    portfolio_sharpes.append(sharpe)

portfolio_returns = np.array(portfolio_returns)
portfolio_risks = np.array(portfolio_risks)
portfolio_sharpes = np.array(portfolio_sharpes)

# 子图2：MVP有效前沿
plt.subplot(2, 2, 2)
plt.scatter(portfolio_risks, portfolio_returns, c=portfolio_sharpes,
            cmap='viridis', s=10, alpha=0.5, label='所有可能组合')
plt.colorbar(label='夏普比率')

# 标记单个资产
for i in range(n_assets):
    plt.scatter(risks[i], returns[i], s=200, marker='D',
                label=f'{asset_names[i]} ({returns[i]:.1%}, {risks[i]:.1%})')

# 找到最小方差组合和最优组合
min_var_idx = np.argmin(portfolio_risks)
max_sharpe_idx = np.argmax(portfolio_sharpes)

plt.scatter(portfolio_risks[min_var_idx], portfolio_returns[min_var_idx],
            s=300, marker='*', color='red', label='最小方差组合')
plt.scatter(portfolio_risks[max_sharpe_idx], portfolio_returns[max_sharpe_idx],
            s=300, marker='*', color='green', label='最大夏普比率组合')

plt.xlabel('风险（标准差）', fontsize=12)
plt.ylabel('预期收益', fontsize=12)
plt.title('均值-方差投资组合理论（MVP）\\n有效前沿与投资机会集', fontsize=14)
plt.legend(loc='upper left', fontsize=9)
plt.grid(True, alpha=0.3)

# ============ 3. 资本资产定价模型（CAPM）============
print("\\n" + "="*50)
print("3. 资本资产定价模型（CAPM）")
print("假设：只有市场风险（β）能解释资产预期收益")

# 生成股票数据
n_stocks = 50
market_returns = np.random.normal(0.0005, 0.015, 252)  # 市场收益

# 每只股票有不同的β和特异性收益
betas = np.random.uniform(0.5, 1.5, n_stocks)
alphas = np.random.normal(0, 0.001, n_stocks)  # 真实Alpha

stock_returns = []
for i in range(n_stocks):
    # CAPM: R_i = α_i + β_i * R_m + ε_i
    epsilon = np.random.normal(0, 0.02, 252)  # 特异性风险
    stock_ret = alphas[i] + betas[i] * market_returns + epsilon
    stock_returns.append(stock_ret)

stock_returns = np.array(stock_returns)
expected_returns_capm = np.mean(stock_returns, axis=1) * 252

# 子图3：CAPM证券市场线（SML）
plt.subplot(2, 2, 3)

# 估计β（简化：使用真实β）
estimated_betas = betas

# 证券市场线：E(R) = R_f + β * (E(R_m) - R_f)
risk_free_rate = 0.02
market_premium = 0.06  # 市场风险溢价
sml_returns = risk_free_rate + estimated_betas * market_premium

# 绘制SML
beta_range = np.linspace(0, 2, 100)
sml_line = risk_free_rate + beta_range * market_premium
plt.plot(beta_range, sml_line, 'r-', linewidth=3, label='证券市场线（SML）')

# 绘制股票
plt.scatter(estimated_betas, expected_returns_capm, s=50, alpha=0.7, label='股票')

# 标记市场组合
plt.scatter(1.0, risk_free_rate + market_premium, s=200, marker='*',
            color='green', label='市场组合')

plt.xlabel('系统风险（β）', fontsize=12)
plt.ylabel('预期收益', fontsize=12)
plt.title('资本资产定价模型（CAPM）\\n证券市场线与股票定价', fontsize=14)
plt.legend()
plt.grid(True, alpha=0.3)

# ============ 4. 套利定价理论（APT）============
print("\\n" + "="*50)
print("4. 套利定价理论（APT）")
print("假设：多个风险因子解释资产预期收益")

# 三个风险因子
factor1_market = market_returns  # 市场因子
factor2_size = np.random.normal(0.0003, 0.010, 252)  # 规模因子
factor3_value = np.random.normal(0.0002, 0.008, 252)  # 价值因子

# 因子风险溢价
lambda1 = 0.06  # 市场风险溢价
lambda2 = 0.04  # 规模风险溢价
lambda3 = 0.03  # 价值风险溢价

# 重新生成股票收益（基于APT）
stock_returns_apt = []
factor_betas = np.random.randn(n_stocks, 3) * 0.5  # 三个因子的载荷

for i in range(n_stocks):
    # APT: R_i = rf + β_i1*λ1 + β_i2*λ2 + β_i3*λ3 + ε_i
    factor_component = (factor_betas[i, 0] * factor1_market +
                       factor_betas[i, 1] * factor2_size +
                       factor_betas[i, 2] * factor3_value)
    epsilon = np.random.normal(0, 0.015, 252)
    stock_ret = risk_free_rate/252 + factor_component + epsilon
    stock_returns_apt.append(stock_ret)

stock_returns_apt = np.array(stock_returns_apt)
expected_returns_apt = np.mean(stock_returns_apt, axis=1) * 252

# 子图4：APT多因子模型
plt.subplot(2, 2, 4)

# 用前两个因子绘制
plt.scatter(factor_betas[:, 0], expected_returns_apt,
            s=np.abs(factor_betas[:, 1])*200+50, alpha=0.7,
            c=factor_betas[:, 2], cmap='coolwarm', label='股票')

# 添加回归平面（简化：只显示第一个因子的影响）
z = np.polyfit(factor_betas[:, 0], expected_returns_apt, 1)
p = np.poly1d(z)
x_line = np.linspace(min(factor_betas[:, 0]), max(factor_betas[:, 0]), 100)
plt.plot(x_line, p(x_line), 'r-', linewidth=2, label='因子1回归线')

plt.xlabel('市场因子载荷 (β₁)', fontsize=12)
plt.ylabel('预期收益', fontsize=12)
plt.title('套利定价理论（APT）\\n多因子模型与风险溢价', fontsize=14)
plt.colorbar(label='价值因子载荷 (β₃)')
plt.legend()
plt.grid(True, alpha=0.3)

plt.tight_layout()
plt.show()

# ============ 理论对比总结 ============
print("\\n" + "="*60)
print("四大理论核心对比：")
print("="*60)

theory_comparison = pd.DataFrame({
    '理论': ['EUT', 'MVP', 'CAPM', 'APT'],
    '核心假设': [
        '效用函数固定，最大化预期效用',
        '只关心均值（收益）和方差（风险）',
        '只有市场风险（β）决定收益',
        '多个风险因子决定收益'
    ],
    '关键变量': [
        '财富、风险厌恶系数γ',
        '预期收益、方差（协方差）',
        'β（系统风险）',
        '多个因子载荷β₁, β₂, ...'
    ],
    '应用场景': [
        '个人决策、保险购买',
        '资产配置、组合构建',
        '资产定价、绩效评估',
        '多因子选股、风险模型'
    ],
    '局限性': [
        '假设太强，现实中效用函数会变化',
        '忽略高阶矩（偏度、峰度）',
        '单因子模型，现实中多因素影响',
        '因子选择主观，可能过拟合'
    ]
})

print(theory_comparison.to_string(index=False))

print("\\n=== 现实中的应用链 ===")
print("1. 你首先用EUT理解自己的风险偏好（我有多怕亏钱？）")
print("2. 用MVP构建投资组合（怎么搭配股票和债券？）")
print("3. 用CAPM评估单个资产定价（这只股票贵还是便宜？）")
print("4. 用APT构建多因子模型（哪些因素真正驱动收益？）")