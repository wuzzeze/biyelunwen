"""
生成第二章序列分解可视化图：原始序列 → 趋势成分 + 季节性成分
使用 ETTm1 数据集的 OT 列，通过滑动平均分解
输出 PDF 到 figures/content/ch2_decomposition_vis.pdf
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import rcParams
import sys
sys.path.insert(0, 'figures/content')
from figure_style import apply_thesis_font
apply_thesis_font()

rcParams['font.size'] = 12

# 读取数据
df = pd.read_csv('../dataset/ETTm1.csv')
# 取前 960 个点（10天，每15分钟一个点，96*10=960）
data = df['OT'].values[:960]
time_idx = np.arange(len(data))

# 滑动平均分解（窗口大小=96，对应1天周期）
kernel_size = 96
# 填充边界
pad_left = kernel_size // 2
pad_right = kernel_size - pad_left - 1
padded = np.pad(data, (pad_left, pad_right), mode='edge')
# 计算趋势
trend = np.convolve(padded, np.ones(kernel_size) / kernel_size, mode='valid')
# 季节性 = 原始 - 趋势
seasonal = data - trend

# 绘图
fig, axes = plt.subplots(3, 1, figsize=(10, 6.5), sharex=True)

# 原始序列
axes[0].plot(time_idx, data, color='#2C3E50', linewidth=0.8)
axes[0].set_ylabel('原始序列', fontsize=13, fontweight='bold')
axes[0].set_title('时间序列分解（ETTm1 - OT）', fontsize=14, fontweight='bold', pad=10)
axes[0].grid(True, alpha=0.3)
axes[0].tick_params(labelsize=10)

# 趋势成分
axes[1].plot(time_idx, trend, color='#E74C3C', linewidth=1.2)
axes[1].set_ylabel('趋势成分', fontsize=13, fontweight='bold')
axes[1].grid(True, alpha=0.3)
axes[1].tick_params(labelsize=10)

# 季节性成分
axes[2].plot(time_idx, seasonal, color='#3498DB', linewidth=0.8)
axes[2].set_ylabel('季节性成分', fontsize=13, fontweight='bold')
axes[2].set_xlabel('时间步', fontsize=13)
axes[2].grid(True, alpha=0.3)
axes[2].tick_params(labelsize=10)

plt.tight_layout()
plt.savefig('figures/content/ch2_decomposition_vis.pdf', format='pdf', dpi=300, bbox_inches='tight')
plt.close()
print('Saved to figures/content/ch2_decomposition_vis.pdf')
