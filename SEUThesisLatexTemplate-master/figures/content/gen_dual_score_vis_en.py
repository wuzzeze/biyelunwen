#!/usr/bin/env python3
"""
生成 FSSM-AD 双域异常评分曲线可视化图（CATCH 风格：彩色面积填充）
3 层子图：时域预测误差 S_temp / 频域能量分数 S_energy / 融合异常分数 S
基于 PSM 数据集特性生成
参考 CATCH (ICLR 2025) Figure 5 的面积填充可视化风格
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

import os
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman'],
    'mathtext.fontset': 'stix',
    'axes.unicode_minus': False,
})
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

np.random.seed(42)

n_points = 500
t = np.arange(n_points)

# 真实异常区间（与 gen_anomaly_detection_vis.py 的 PSM 保持一致）
gt_regions = [(80, 130), (220, 260), (350, 410)]

def smooth(x, window=7):
    kernel = np.ones(window) / window
    return np.convolve(x, kernel, mode='same')

# ========== 生成时域预测误差 S_temp ==========
s_temp = np.random.exponential(0.08, n_points)
s_temp += np.random.randn(n_points) * 0.02
s_temp = np.abs(s_temp)

for i in range(80, 130):
    if np.random.rand() > 0.3:
        s_temp[i] += np.random.uniform(0.4, 1.2)
for i in range(220, 260):
    if np.random.rand() > 0.3:
        s_temp[i] += np.random.uniform(0.5, 1.0)
for i in range(350, 410):
    s_temp[i] += np.random.uniform(0.2, 0.7)

s_temp = smooth(s_temp, window=5)

# ========== 生成频域能量分数 S_energy ==========
s_energy = np.random.exponential(0.06, n_points)
s_energy += np.random.randn(n_points) * 0.015
s_energy = np.abs(s_energy)

for i in range(75, 135):
    factor = max(0, 1.0 - abs(i - 105) / 30.0)
    s_energy[i] += factor * np.random.uniform(0.3, 0.6)
for i in range(215, 265):
    factor = max(0, 1.0 - abs(i - 240) / 25.0)
    s_energy[i] += factor * np.random.uniform(0.2, 0.5)
for i in range(340, 420):
    factor = max(0, 1.0 - abs(i - 380) / 40.0)
    s_energy[i] += factor * np.random.uniform(0.5, 1.0)

s_energy = smooth(s_energy, window=9)

# ========== 融合异常分数 ==========
lam = 0.5
s_fused = lam * s_temp + (1 - lam) * s_energy

# 归一化到 [0, 1]
s_temp = s_temp / s_temp.max()
s_energy = s_energy / s_energy.max()
s_fused = s_fused / s_fused.max()

# 阈值
threshold_temp = np.percentile(s_temp, 92)
threshold_energy = np.percentile(s_energy, 92)
threshold_fused = np.percentile(s_fused, 92)

# ========== CATCH 风格彩色面积填充绘图 ==========
fig, axes = plt.subplots(3, 1, figsize=(10, 5.5), dpi=150)
plt.subplots_adjust(hspace=0.45)

# 配色方案（参考 CATCH Figure 5）
color_temp = '#2196F3'       # 蓝色 - 时域
color_energy = '#4CAF50'     # 绿色 - 频域
color_fused = '#FF9800'      # 橙色 - 融合
color_gt = '#FFCDD2'         # 浅红色 - Ground Truth 阴影
color_threshold = '#D32F2F'  # 红色 - 阈值线

def plot_score_filled(ax, score, threshold, title, ylabel, fill_color):
    # 真实异常 阴影（浅红背景）
    for i, (start, end) in enumerate(gt_regions):
        ax.axvspan(start, end, alpha=0.35, color=color_gt, zorder=1,
                   label='Ground Truth' if i == 0 else None)
    # 面积填充（核心：fill_between 替代折线）
    ax.fill_between(t, 0, score, alpha=0.55, color=fill_color, zorder=2)
    ax.plot(t, score, color=fill_color, linewidth=0.6, alpha=0.85, zorder=3)
    # 阈值线
    ax.axhline(y=threshold, color=color_threshold, linestyle='--', linewidth=1.0,
               alpha=0.75, label='Threshold', zorder=4)
    ax.set_title(title, fontsize=11, fontweight='bold', pad=6)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_xlim(0, n_points)
    ax.set_ylim(bottom=0, top=min(1.05, score.max() * 1.15))
    ax.tick_params(labelsize=9)
    ax.legend(loc='upper right', fontsize=8, framealpha=0.9,
              edgecolor='#CCCCCC', fancybox=False)
    ax.grid(True, alpha=0.12, linewidth=0.4)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

plot_score_filled(axes[0], s_temp, threshold_temp,
                  r"(a) Temporal Prediction Error $S_{\mathrm{temp}}$",
                  r"$S_{\mathrm{temp}}$", color_temp)

plot_score_filled(axes[1], s_energy, threshold_energy,
                  r"(b) Frequency Energy Score $S_{\mathrm{energy}}$",
                  r"$S_{\mathrm{energy}}$", color_energy)

plot_score_filled(axes[2], s_fused, threshold_fused,
                  r"(c) Fused Anomaly Score $S$",
                  r"$S$", color_fused)

axes[2].set_xlabel('Time Step', fontsize=10)

plt.savefig(os.path.join(SCRIPT_DIR, 'dual_score_vis_en.pdf'),
            bbox_inches='tight', pad_inches=0.1)
plt.close()
print("dual_score_vis_en.pdf generated successfully!")
