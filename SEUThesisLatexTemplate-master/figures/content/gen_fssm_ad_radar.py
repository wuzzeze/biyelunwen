#!/usr/bin/env python3
"""
第四章 FSSM-AD 主实验结果雷达图
5 个轴 = 5 个数据集的 Aff-F1（越大越好，外圈=性能好）
6 条线 = FSSM-AD + 5 个代表性基线
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# ============ 字体配置 ============
from figure_style import apply_thesis_font
apply_thesis_font()

# ============ 数据（Aff-F1） ============
datasets = ['PSM', 'MSL', 'SMAP', 'SMD', 'SWaT']

data = {
    'FSSM-AD':      [0.871, 0.748, 0.675, 0.819, 0.803],
    'iTransformer': [0.854, 0.710, 0.608, 0.778, 0.718],
    'DCdetector':   [0.682, 0.694, 0.636, 0.639, 0.696],
    'DLinear':      [0.831, 0.725, 0.586, 0.769, 0.736],
    'TimesNet':     [0.842, 0.734, 0.625, 0.789, 0.793],
    'CATCH':        [0.859, 0.740, 0.668, 0.810, 0.755],
}

# ============ 配色 ============
styles = {
    'FSSM-AD':      {'color': '#e74c3c', 'lw': 2.8, 'marker': 'o', 'ms': 7, 'alpha': 0.20, 'zorder': 10},
    'iTransformer': {'color': '#3498db', 'lw': 1.8, 'marker': 's', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
    'DCdetector':   {'color': '#e67e22', 'lw': 1.8, 'marker': 'D', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
    'DLinear':      {'color': '#27ae60', 'lw': 1.8, 'marker': '^', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
    'TimesNet':     {'color': '#9b59b6', 'lw': 1.8, 'marker': 'v', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
    'CATCH':        {'color': '#1abc9c', 'lw': 1.8, 'marker': 'P', 'ms': 5, 'alpha': 0.0,  'zorder': 5},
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
ax.set_xticklabels(datasets, fontsize=12, fontweight='bold')

# 设置径向范围
ax.set_ylim(0.55, 0.90)
ax.set_yticks([0.60, 0.65, 0.70, 0.75, 0.80, 0.85])
ax.set_yticklabels(['0.60', '0.65', '0.70', '0.75', '0.80', '0.85'], fontsize=8, color='#888')

# 网格样式
ax.spines['polar'].set_visible(False)
ax.grid(color='#ddd', linewidth=0.6)

# 画各方法（先画弱的，再画强的在上面）
for name in ['DCdetector', 'DLinear', 'TimesNet', 'iTransformer', 'CATCH', 'FSSM-AD']:
    vals = data[name] + data[name][:1]
    s = styles[name]
    ax.plot(angles, vals, color=s['color'], linewidth=s['lw'],
            marker=s['marker'], markersize=s['ms'],
            label=name, zorder=s['zorder'])
    if s['alpha'] > 0:
        ax.fill(angles, vals, color=s['color'], alpha=s['alpha'], zorder=s['zorder']-1)

# 在 FSSM-AD 的每个顶点标注数值
fssm_vals = data['FSSM-AD'] + data['FSSM-AD'][:1]
for i in range(N):
    angle = angles[i]
    val = fssm_vals[i]
    ax.annotate(f'{val:.3f}',
                xy=(angle, val), xytext=(0, 12),
                textcoords='offset points', ha='center', va='bottom',
                fontsize=8.5, fontweight='bold', color='#e74c3c')

# 图例
ax.legend(loc='lower right', bbox_to_anchor=(1.25, -0.05),
          fontsize=9, frameon=True, fancybox=True, shadow=False,
          edgecolor='#ccc', ncol=2)

plt.tight_layout()

# ============ 保存 ============
OUT_DIR = '/Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content'
plt.savefig(f'{OUT_DIR}/fssm_ad_radar.pdf', format='pdf', bbox_inches='tight', pad_inches=0.1)
plt.savefig(f'{OUT_DIR}/fssm_ad_radar.svg', format='svg', bbox_inches='tight', pad_inches=0.1)
plt.close()
print("fssm_ad_radar.pdf generated successfully!")
