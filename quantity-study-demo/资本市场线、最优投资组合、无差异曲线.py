import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

print("=== 资本市场线、最优投资组合、无差异曲线 ===")
print("假设我们有三种风险资产：股票、债券、商品")
print("还有一个无风险资产（年化3%的国债）")

# 参数设置
np.random.seed(42)
n_assets = 3
asset_names = ['股票', '债券', '商品']
risk_free_rate = 0.03  # 无风险利率3%

# 模拟资产参数
returns = np.array([0.12, 0.06, 0.09])  # 预期收益：股票12%，债券6%，商品9%
risks = np.array([0.20, 0.08, 0.15])    # 风险：股票20%，债券8%，商品15%

# 相关性矩阵（简化）
corr_matrix = np.array([
    [1.0, 0.2, 0.5],
    [0.2, 1.0, 0.1],
    [0.5, 0.1, 1.0]
])

# 协方差矩阵
cov_matrix = np.outer(risks, risks) * corr_matrix

print("\n资产参数：")
for i in range(n_assets):
    print(f"{asset_names[i]}: 收益={returns[i]:.1%}, 风险={risks[i]:.1%}")

# 生成随机投资组合
n_portfolios = 5000
portfolio_returns = []
portfolio_risks = []
portfolio_sharpes = []

for _ in range(n_portfolios):
    # 随机权重（允许做空）
    weights = np.random.randn(n_assets)
    weights = weights / np.sum(weights)  # 归一化
    
    # 计算组合收益和风险
    port_return = np.dot(weights, returns)
    port_risk = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    sharpe = (port_return - risk_free_rate) / port_risk
    
    portfolio_returns.append(port_return)
    portfolio_risks.append(port_risk)
    portfolio_sharpes.append(sharpe)

portfolio_returns = np.array(portfolio_returns)
portfolio_risks = np.array(portfolio_risks)
portfolio_sharpes = np.array(portfolio_sharpes)

# 找到最优投资组合（最大夏普比率）
def negative_sharpe(weights):
    port_return = np.dot(weights, returns)
    port_risk = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
    return -(port_return - risk_free_rate) / port_risk

# 优化
constraints = [{'type': 'eq', 'fun': lambda x: np.sum(x) - 1}]  # 权重和为1
bounds = [(-0.5, 1.5) for _ in range(n_assets)]  # 允许适度做空
initial_weights = np.array([1/3, 1/3, 1/3])

result = minimize(negative_sharpe, initial_weights, method='SLSQP',
                  bounds=bounds, constraints=constraints)

optimal_weights = result.x
optimal_return = np.dot(optimal_weights, returns)
optimal_risk = np.sqrt(np.dot(optimal_weights.T, np.dot(cov_matrix, optimal_weights)))
optimal_sharpe = (optimal_return - risk_free_rate) / optimal_risk

print("\n=== 最优投资组合（市场组合）===")
print("权重分配：")
for i in range(n_assets):
    print(f"{asset_names[i]}: {optimal_weights[i]:.1%}")
print(f"预期收益: {optimal_return:.2%}")
print(f"风险: {optimal_risk:.2%}")
print(f"夏普比率: {optimal_sharpe:.3f}")

# 资本市场线（CML）
cml_risks = np.linspace(0, 0.25, 100)
cml_returns = risk_free_rate + optimal_sharpe * cml_risks

# 绘制完整图表
plt.figure(figsize=(15, 10))

# 子图1：CML与有效前沿
plt.subplot(2, 2, 1)
plt.scatter(portfolio_risks, portfolio_returns, c=portfolio_sharpes, 
            cmap='viridis', s=10, alpha=0.5, label='所有可能组合')
plt.colorbar(label='夏普比率')

# 绘制CML
plt.plot(cml_risks, cml_returns, 'r-', linewidth=3, label='资本市场线（CML）')

# 标记关键点
plt.scatter(0, risk_free_rate, s=200, marker='D', color='black', 
            label=f'无风险资产 ({risk_free_rate:.1%})')
plt.scatter(optimal_risk, optimal_return, s=300, marker='*', color='red',
            label=f'最优投资组合\n夏普比率={optimal_sharpe:.2f}')

# 标记单个资产
for i in range(n_assets):
    plt.scatter(risks[i], returns[i], s=150, marker='o', 
                label=f'{asset_names[i]} ({returns[i]:.1%}, {risks[i]:.1%})')

plt.xlabel('风险（年化波动率）', fontsize=12)
plt.ylabel('预期收益（年化收益率）', fontsize=12)
plt.title('资本市场线与投资机会集', fontsize=14)
plt.legend(loc='upper left', fontsize=9)
plt.grid(True, alpha=0.3)
plt.xlim(0, 0.25)
plt.ylim(0, 0.20)

# 子图2：无差异曲线
plt.subplot(2, 2, 2)

# 绘制不同风险厌恶程度的无差异曲线
risk_averse_levels = [0.5, 1.0, 2.0, 5.0]  # 风险厌恶系数A
colors = ['blue', 'green', 'orange', 'purple']

for A, color in zip(risk_averse_levels, colors):
    # 无差异曲线方程：U = E(r) - 0.5*A*σ²
    # 即：E(r) = U + 0.5*A*σ²
    risks_line = np.linspace(0, 0.25, 100)
    # 假设效用水平U=0.05（5%）
    utility = 0.05
    returns_line = utility + 0.5 * A * risks_line**2
    plt.plot(risks_line, returns_line, '-', color=color, linewidth=2,
             label=f'无差异曲线 A={A}（风险厌恶程度）')

# 标记最优选择点
plt.scatter(optimal_risk, optimal_return, s=300, marker='*', color='red',
            label='最优投资组合')

# 绘制一条通过最优组合的无差异曲线（假设A=1）
A_optimal = 1.0
utility_optimal = optimal_return - 0.5 * A_optimal * optimal_risk**2
risks_optimal = np.linspace(0, 0.25, 100)
returns_optimal_line = utility_optimal + 0.5 * A_optimal * risks_optimal**2
plt.plot(risks_optimal, returns_optimal_line, 'r--', linewidth=2,
         label=f'通过最优点的无差异曲线')

plt.xlabel('风险（年化波动率）', fontsize=12)
plt.ylabel('预期收益（年化收益率）', fontsize=12)
plt.title('无差异曲线与投资者偏好', fontsize=14)
plt.legend(loc='upper left', fontsize=9)
plt.grid(True, alpha=0.3)
plt.xlim(0, 0.25)
plt.ylim(0, 0.20)

# 子图3：CML与无差异曲线的切点
plt.subplot(2, 2, 3)

# 绘制CML
plt.plot(cml_risks, cml_returns, 'r-', linewidth=3, label='CML')

# 绘制不同投资者的最优选择
investor_types = [
    {'name': '保守投资者', 'A': 5.0, 'color': 'blue'},
    {'name': '稳健投资者', 'A': 2.0, 'color': 'green'},
    {'name': '激进投资者', 'A': 0.5, 'color': 'orange'}
]

for investor in investor_types:
    A = investor['A']
    # 找到CML与无差异曲线的切点
    # CML: E(r) = rf + Sharpe * σ
    # 无差异曲线: E(r) = U + 0.5*A*σ²
    # 切点条件：斜率相等：Sharpe = A*σ
    # 所以：σ = Sharpe / A
    sigma_tangent = optimal_sharpe / A
    return_tangent = risk_free_rate + optimal_sharpe * sigma_tangent
    
    # 计算投资于风险组合的比例
    # 风险组合比例y = σ / σ_market (CML上)
    y_ratio = sigma_tangent / optimal_risk
    rf_ratio = 1 - y_ratio
    
    plt.scatter(sigma_tangent, return_tangent, s=200, marker='o', 
                color=investor['color'],
                label=f"{investor['name']} (A={A})\n风险资产{y_ratio:.0%}，无风险资产{rf_ratio:.0%}")
    
    # 绘制该投资者的无差异曲线
    risks_line = np.linspace(0, 0.25, 100)
    returns_line = return_tangent + 0.5 * A * (risks_line**2 - sigma_tangent**2)
    plt.plot(risks_line, returns_line, '--', color=investor['color'], alpha=0.5)

# 标记关键点
plt.scatter(0, risk_free_rate, s=200, marker='D', color='black')
plt.scatter(optimal_risk, optimal_return, s=300, marker='*', color='red',
            label='最优风险组合（市场组合）')

plt.xlabel('风险（年化波动率）', fontsize=12)
plt.ylabel('预期收益（年化收益率）', fontsize=12)
plt.title('不同投资者的最优选择', fontsize=14)
plt.legend(loc='upper left', fontsize=9)
plt.grid(True, alpha=0.3)
plt.xlim(0, 0.25)
plt.ylim(0, 0.20)

# 子图4：实际资产配置
plt.subplot(2, 2, 4)

# 计算不同风险厌恶投资者的实际配置
A_values = np.linspace(0.1, 10, 50)
stock_allocations = []
bond_allocations = []
cash_allocations = []

for A in A_values:
    # 最优风险资产比例
    y = optimal_sharpe / A
    # 如果y>1，需要借钱投资
    if y > 1:
        borrow = y - 1
        cash = -borrow
    else:
        borrow = 0
        cash = 1 - y
    
    # 在风险组合内的分配
    stock_pct = y * optimal_weights[0]
    bond_pct = y * optimal_weights[1]
    commodity_pct = y * optimal_weights[2]
    
    stock_allocations.append(stock_pct * 100)
    bond_allocations.append(bond_pct * 100)
    cash_allocations.append(cash * 100)

plt.stackplot(A_values, stock_allocations, bond_allocations, cash_allocations,
              labels=['股票', '债券', '现金'], alpha=0.8)

# 标记几个典型投资者
for A in [0.5, 2.0, 5.0]:
    idx = np.argmin(np.abs(A_values - A))
    stock_pct = stock_allocations[idx]
    bond_pct = bond_allocations[idx]
    cash_pct = cash_allocations[idx]
    plt.axvline(x=A, color='gray', linestyle=':', alpha=0.5)
    plt.text(A, 105, f'A={A}\n股:{stock_pct:.0f}%\n债:{bond_pct:.0f}%\n现:{cash_pct:.0f}%', 
             ha='center', fontsize=8)

plt.xlabel('风险厌恶系数 A', fontsize=12)
plt.ylabel('资产配置比例 (%)', fontsize=12)
plt.title('风险厌恶程度与资产配置', fontsize=14)
plt.legend(loc='upper right')
plt.grid(True, alpha=0.3)
plt.xlim(0.1, 10)
plt.ylim(0, 120)

plt.tight_layout()
plt.show()

print("\n=== 关键概念总结 ===")
print("1. 资本市场线（CML）：无风险资产与最优风险组合的连线，代表最佳投资机会")
print("2. 最优投资组合：CML与有效前沿的切点，夏普比率最高")
print("3. 无差异曲线：相同效用水平的风险-收益组合，斜率反映风险厌恶程度")
print("4. 最优选择：CML与无差异曲线的切点，实现风险-收益的最佳平衡")

print("\n=== 实际应用 ===")
print("1. 保守投资者（A=5）：更多配置无风险资产")
print("2. 稳健投资者（A=2）：适中配置风险资产")
print("3. 激进投资者（A=0.5）：可能借钱加仓风险资产")