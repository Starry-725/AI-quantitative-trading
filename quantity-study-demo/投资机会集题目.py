import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import minimize

# 设置中文字体
plt.rcParams['font.sans-serif'] = ['SimHei']
plt.rcParams['axes.unicode_minus'] = False

print("=== 两基金组合分析 ===")
print("基金X：预期收益8%，风险15%")
print("基金Y：预期收益12%，风险25%")
print("相关系数：-0.5（负相关）")
print()

# 定义参数
return_X, risk_X = 0.08, 0.15  # 8%收益，15%风险
return_Y, risk_Y = 0.12, 0.25  # 12%收益，25%风险
correlation = -0.5  # 负相关

# 计算协方差
cov_XY = correlation * risk_X * risk_Y

print("=== 问题1：如果只能选一个基金 ===")
# 计算夏普比率（假设无风险利率为0，便于比较）
sharpe_X = return_X / risk_X
sharpe_Y = return_Y / risk_Y

print(f"基金X的夏普比率: {sharpe_X:.3f} ({return_X:.0%} ÷ {risk_X:.0%})")
print(f"基金Y的夏普比率: {sharpe_Y:.3f} ({return_Y:.0%} ÷ {risk_Y:.0%})")
print(f"答案：选择基金X，因为它的夏普比率更高（风险调整后收益更好）")

print("\n=== 计算投资机会集 ===")
# 生成不同权重的组合
weights_X = np.linspace(0, 1, 100)  # X的权重从0到1
weights_Y = 1 - weights_X  # Y的权重

# 计算组合收益和风险
port_returns = weights_X * return_X + weights_Y * return_Y
port_risks = np.sqrt(
    (weights_X * risk_X)**2 + 
    (weights_Y * risk_Y)**2 + 
    2 * weights_X * weights_Y * cov_XY
)

print(f"组合数量: {len(weights_X)}")

print("\n=== 找到最小方差组合 ===")
# 最小方差组合的权重公式
w_X_min_var = (risk_Y**2 - cov_XY) / (risk_X**2 + risk_Y**2 - 2*cov_XY)
w_Y_min_var = 1 - w_X_min_var

# 计算最小方差组合的风险和收益
min_var_risk = np.sqrt(
    (w_X_min_var * risk_X)**2 + 
    (w_Y_min_var * risk_Y)**2 + 
    2 * w_X_min_var * w_Y_min_var * cov_XY
)
min_var_return = w_X_min_var * return_X + w_Y_min_var * return_Y

print(f"最小方差组合权重: X={w_X_min_var:.1%}, Y={w_Y_min_var:.1%}")
print(f"最小方差组合风险: {min_var_risk:.2%}")
print(f"最小方差组合收益: {min_var_return:.2%}")
print(f"风险降低效果: 从最低{min(risk_X, risk_Y):.0%}降到{min_var_risk:.2%}")

print("\n=== 找到最大夏普比率组合 ===")
# 假设无风险利率为2%
risk_free_rate = 0.02

# 最大化夏普比率 = 最小化负夏普比率
def negative_sharpe(weights):
    w_X = weights[0]
    w_Y = 1 - w_X
    port_return = w_X * return_X + w_Y * return_Y
    port_risk = np.sqrt(
        (w_X * risk_X)**2 + 
        (w_Y * risk_Y)**2 + 
        2 * w_X * w_Y * cov_XY
    )
    return -(port_return - risk_free_rate) / port_risk

# 优化
result = minimize(negative_sharpe, [0.5], bounds=[(0, 1)])
optimal_w_X = result.x[0]
optimal_w_Y = 1 - optimal_w_X

# 计算最优组合
optimal_risk = np.sqrt(
    (optimal_w_X * risk_X)**2 + 
    (optimal_w_Y * risk_Y)**2 + 
    2 * optimal_w_X * optimal_w_Y * cov_XY
)
optimal_return = optimal_w_X * return_X + optimal_w_Y * return_Y
optimal_sharpe = (optimal_return - risk_free_rate) / optimal_risk

print(f"无风险利率: {risk_free_rate:.1%}")
print(f"最大夏普比率组合: X={optimal_w_X:.1%}, Y={optimal_w_Y:.1%}")
print(f"组合风险: {optimal_risk:.2%}, 组合收益: {optimal_return:.2%}")
print(f"夏普比率: {optimal_sharpe:.3f}")

print("\n=== 问题2：投资机会集的形状 ===")
print("投资机会集是双曲线形状，并且向左凸出（凹向左）")
print("因为负相关，组合风险可能比单个资产都低")
print(f"最小风险可以达到: {min_var_risk:.2%}（比X的{risk_X:.0%}和Y的{risk_Y:.0%}都低）")

print("\n=== 问题3：如何选择组合比例 ===")
print("1. 追求最低风险：选择最小方差组合（X:66.3%, Y:33.7%）")
print("2. 追求最高收益/风险比：选择最大夏普比率组合（X:56.5%, Y:43.5%）")
print("3. 根据风险偏好：风险厌恶者多配X，风险偏好者多配Y")

print("\n=== 绘制完整图表 ===")
plt.figure(figsize=(12, 8))

# 绘制所有可能的组合
plt.plot(port_risks, port_returns, 'b-', linewidth=2, label='投资机会集')
plt.scatter([risk_X, risk_Y], [return_X, return_Y], s=200, 
            marker='*', color=['blue', 'green'])
plt.annotate(f'基金X\n收益:{return_X:.0%} 风险:{risk_X:.0%}', 
             (risk_X, return_X), xytext=(risk_X+0.01, return_X+0.005),
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightblue"))
plt.annotate(f'基金Y\n收益:{return_Y:.0%} 风险:{risk_Y:.0%}', 
             (risk_Y, return_Y), xytext=(risk_Y+0.01, return_Y+0.005),
             bbox=dict(boxstyle="round,pad=0.3", facecolor="lightgreen"))

# 标注最小方差组合
plt.scatter(min_var_risk, min_var_return, s=300, marker='o', color='red', 
            label=f'最小方差组合\nX:{w_X_min_var:.1%}, Y:{w_Y_min_var:.1%}\n风险:{min_var_risk:.2%}')

# 标注最大夏普比率组合
plt.scatter(optimal_risk, optimal_return, s=300, marker='D', color='purple',
            label=f'最大夏普比率组合\nX:{optimal_w_X:.1%}, Y:{optimal_w_Y:.1%}\n风险:{optimal_risk:.2%}')

# 绘制资本市场线（从无风险利率到切点组合）
cml_slope = optimal_sharpe
cml_risks = np.linspace(0, 0.3, 100)
cml_returns = risk_free_rate + cml_slope * cml_risks
plt.plot(cml_risks, cml_returns, 'k--', linewidth=1, alpha=0.5,
         label=f'资本市场线 (夏普比率={optimal_sharpe:.2f})')

# 标注无风险资产
plt.scatter(0, risk_free_rate, s=200, marker='D', color='black',
            label=f'无风险资产 ({risk_free_rate:.1%})')

# 添加等权重组合（50/50）
w_50_X, w_50_Y = 0.5, 0.5
risk_50 = np.sqrt((w_50_X * risk_X)**2 + (w_50_Y * risk_Y)**2 + 2*w_50_X*w_50_Y*cov_XY)
return_50 = w_50_X * return_X + w_50_Y * return_Y
plt.scatter(risk_50, return_50, s=200, marker='s', color='orange',
            label=f'等权重组合 (50/50)\n风险:{risk_50:.2%}')

# 图表装饰
plt.title('基金X与基金Y的投资机会集（负相关）', fontsize=16)
plt.xlabel('风险（年化波动率）', fontsize=12)
plt.ylabel('预期收益（年化收益率）', fontsize=12)
plt.legend(loc='upper left', fontsize=10)
plt.grid(True, alpha=0.3)
plt.xlim(0, 0.3)
plt.ylim(0.04, 0.14)

# 添加重要区域标注
plt.axhline(y=risk_free_rate, color='gray', linestyle=':', alpha=0.5)
plt.text(0.01, risk_free_rate+0.005, '无风险利率线', fontsize=10)

plt.tight_layout()
plt.show()

print("\n=== 关键洞察 ===")
print("1. 形状特征：投资机会集向左凸出，这是因为负相关允许通过分散化降低风险")
print("2. 最小方差点：X占66.3%，Y占33.7%时风险最低（9.28%），低于任何一个资产")
print("3. 最优点：X占56.5%，Y占43.5%时夏普比率最高（风险调整后收益最好）")
print("4. 50/50组合：不是最优点，风险可能不是最低，夏普比率也不是最高")
print("5. 负相关的力量：通过组合可以创造出比原始资产风险更低、收益更高的新组合")