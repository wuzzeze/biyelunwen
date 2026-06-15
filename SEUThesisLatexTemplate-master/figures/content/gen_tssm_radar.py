#!/usr/bin/env python3
"""
第三章 TSSM 主实验结果雷达图
7 个轴 = 7 个数据集的 Avg MSE（使用 1-MSE 反转，外圈=性能好）
6 条线 = TSSM + 5 个代表性基线
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# ============ 字体配置 ============
from figure_style import apply_thesis_font
apply_thesis_font()

# ============ 数据（Avg MSE） ============
datasets = ['Weather', 'ETTh1', 'ETTh2', 'ETTm1', 'ETTm2', 'ECL', 'Traffic']

raw_mse = {
    'TSSM':         [0.227, 0.393, 0.360, 0.366, 0.266, 0.162, 0.395],
    'iTransformer': [0.258, 0.452, 0.383, 0.407, 0.288, 0.178, 0.428],
    'SDE-Mamba':    [0.288, 0.479, 0.388, 0.408, 0.306, 0.213, 0.609],
    'DLinear':      [0.265, 0.456, 0.431, 0.403, 0.350, 0.212, 0.625],
    'TimesNet':     [0.259, 0.456, 0.414, 0.400, 0.291, 0.193, 0.620],
    'SKOLR':        [0.231, 0.386, 0.369, 0.340, 0.268, 0.172, 0.398],
}

# 反转：score = 1 - MSE（越大越好）
data = {k: [1 - v for v in vals] for k, vals in raw_mse.items()}

# ============ 配色 ============
styles = {
    'TSSM':         {'color': '#e74c3c', 'lw': 2.8, 'marker': 'o', 'ms': 7, 'alpha': 0.20, 'zorder': 10},
    'iTransformer': {'color': '#3498db', 'lw': 1.8, 'marker': 's', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
    'SDE-Mamba':    {'color': '#e67e22', 'lw': 1.8, 'marker': 'D', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
    'DLinear':      {'color': '#27ae60', 'lw': 1.8, 'marker': '^', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
    'TimesNet':     {'color': '#9b59b6', 'lw': 1.8, 'marker': 'v', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
    'SKOLR':        {'color': '#1abc9c', 'lw': 1.8, 'marker': 'P', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
}

# ============ 绘图 ============
N = len(datasets)
angles = np.linspace(0, 2 * np.pi, N, endpoint=False).tolist()
angles += angles[:1]  # 闭合

fig, ax = plt.subplots(figsize=(7, 7), subplot_kw=dict(polar=True), dpi=150)

# 设置起始角度和方向
ax.set_theta_offset(np.pi / 2)
ax.set_theta_direction(-1)

# 设置轴标签
ax.set_xticks(angles[:-1])
ax.set_xticklabels(datasets, fontsize=11, fontweight='bold')

# 设置径向范围
ax.set_ylim(0.35, 0.85)
ax.set_yticks([0.4, 0.5, 0.6, 0.7, 0.8])
ax.set_yticklabels(['0.4', '0.5', '0.6', '0.7', '0.8'], fontsize=8, color='#888')

# 网格样式
ax.spines['polar'].set_visible(False)
ax.grid(color='#ddd', linewidth=0.6)

# 画各方法
for name in ['SDE-Mamba', 'DLinear', 'TimesNet', 'iTransformer', 'SKOLR', 'TSSM']:
    vals = data[name] + data[name][:1]
    s = styles[name]
    ax.plot(angles, vals, color=s['color'], linewidth=s['lw'],
            marker=s['marker'], markersize=s['ms'],
            label=name, zorder=s['zorder'])
    if s['alpha'] > 0:
        ax.fill(angles, vals, color=s['color'], alpha=s['alpha'], zorder=s['zorder']-1)

# 在 TSSM 的每个顶点标注数值
tssm_vals = data['TSSM'] + data['TSSM'][:1]
for i in range(N):
    angle = angles[i]
    val = tssm_vals[i]
    # 标注原始 MSE 值
    mse_val = raw_mse['TSSM'][i]
    ax.annotate(f'{mse_val:.3f}',
                xy=(angle, val), xytext=(0, 12),
                textcoords='offset points', ha='center', va='bottom',
                fontsize=8, fontweight='bold', color='#e74c3c')

# 图例
ax.legend(loc='lower right', bbox_to_anchor=(1.25, -0.05),
          fontsize=9, frameon=True, fancybox=True, shadow=False,
          edgecolor='#ccc', ncol=2)

plt.tight_layout()

# ============ 保存 ============
OUT_DIR = '/Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content'
plt.savefig(f'{OUT_DIR}/tssm_radar.pdf', format='pdf', bbox_inches='tight', pad_inches=0.1)
plt.savefig(f'{OUT_DIR}/tssm_radar.svg', format='svg', bbox_inches='tight', pad_inches=0.1)
plt.close()
print("tssm_radar.pdf generated successfully!")
