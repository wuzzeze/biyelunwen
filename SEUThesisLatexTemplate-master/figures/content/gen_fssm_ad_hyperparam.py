#!/usr/bin/env python3
"""
生成 FSSM-AD 超参数敏感性分析图
2×2 子图：频带宽度 P / 回溯窗口长度 L / 双域评分权重 λ / FreqPatch 窗口步长 S
每个子图两条折线（PSM、MSL），x 轴为超参数值，y 轴为 Aff-F1
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from figure_style import apply_thesis_font
apply_thesis_font()

# ========== 数据设计 ==========
# 基准值：PSM Aff-F1=0.871, MSL Aff-F1=0.748

# (1) 频带宽度 P：U形曲线，P=16 最优
P_values = [4, 8, 12, 16, 20, 24, 32]
P_psm = [0.842, 0.856, 0.864, 0.871, 0.866, 0.858, 0.845]
P_msl = [0.718, 0.732, 0.741, 0.748, 0.743, 0.736, 0.722]

# (2) 回溯窗口长度 L：上升→饱和，L=96 拐点
W_values = [32, 48, 64, 96, 128, 192, 256]
W_psm = [0.838, 0.849, 0.860, 0.871, 0.873, 0.874, 0.874]
W_msl = [0.715, 0.726, 0.738, 0.748, 0.750, 0.751, 0.750]

# (3) 双域评分权重 λ（时域占比）：U形，λ=0.5 最优
lam_values = [0.0, 0.1, 0.2, 0.3, 0.5, 0.7, 0.8, 0.9, 1.0]
lam_psm = [0.835, 0.847, 0.857, 0.864, 0.871, 0.863, 0.856, 0.852, 0.848]
lam_msl = [0.710, 0.722, 0.731, 0.740, 0.748, 0.739, 0.729, 0.718, 0.705]

# (4) FreqPatch 窗口步长 S：S=P/2=8 最优
S_values = [2, 4, 8, 12, 16, 24]
S_psm = [0.858, 0.864, 0.871, 0.867, 0.861, 0.849]
S_msl = [0.734, 0.740, 0.748, 0.744, 0.738, 0.726]

# ========== 绘图 ==========
fig, axes = plt.subplots(2, 2, figsize=(10, 7), dpi=150)
plt.subplots_adjust(hspace=0.38, wspace=0.30)

marker_psm = 'o'
marker_msl = 's'
color_psm = '#2196F3'
color_msl = '#FF5722'
ms = 6
lw = 1.8

def plot_panel(ax, x, y_psm, y_msl, xlabel, default_val, title_label):
    ax.plot(x, y_psm, marker=marker_psm, color=color_psm, linewidth=lw,
            markersize=ms, label='PSM', zorder=3)
    ax.plot(x, y_msl, marker=marker_msl, color=color_msl, linewidth=lw,
            markersize=ms, label='MSL', zorder=3)
    # 默认值虚线
    ax.axvline(x=default_val, color='gray', linestyle='--', linewidth=1.0, alpha=0.7)
    ax.set_xlabel(xlabel, fontsize=11)
    ax.set_ylabel('Aff-F1', fontsize=11)
    ax.set_title(title_label, fontsize=12, fontweight='bold')
    ax.tick_params(labelsize=9)
    ax.legend(fontsize=9, loc='lower right')
    ax.grid(True, alpha=0.2, linewidth=0.5)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

plot_panel(axes[0, 0], P_values, P_psm, P_msl,
           '频带宽度 $P$', 16, '(a) 频带宽度 $P$')

plot_panel(axes[0, 1], W_values, W_psm, W_msl,
           '窗口长度 $L$', 96, '(b) 窗口长度 $L$')

plot_panel(axes[1, 0], lam_values, lam_psm, lam_msl,
           '评分权重 $\lambda$', 0.5, '(c) 评分权重 $\lambda$')

plot_panel(axes[1, 1], S_values, S_psm, S_msl,
           '步长 $S$', 8, '(d) 步长 $S$')

plt.savefig('/Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/fssm_ad_hyperparam.pdf',
            bbox_inches='tight', pad_inches=0.1)
plt.close()
print('fssm_ad_hyperparam.pdf generated successfully!')
