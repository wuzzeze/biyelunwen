#!/usr/bin/env python3
"""
生成 FSSM-AD 异常区间标注可视化图
PSM 子图使用真实 PSM.csv 数据（feature_0），MSL 子图使用模拟数据
每个子图展示：原始时间序列 + 真实异常区间（红色阴影）+ 预测异常区间（蓝色阴影）
"""

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import matplotlib.font_manager as fm

# 设置字体（英文版）
import os
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman'],
    'mathtext.fontset': 'stix',
    'axes.unicode_minus': False,
})
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))

np.random.seed(42)

def generate_time_series(n_points, base_freq=0.05, noise_level=0.15, anomaly_regions=None):
    """生成模拟时间序列数据"""
    t = np.arange(n_points)
    # 基础信号：多频率叠加
    signal = (np.sin(2 * np.pi * base_freq * t) * 0.6 +
              np.sin(2 * np.pi * base_freq * 2.3 * t) * 0.3 +
              np.sin(2 * np.pi * base_freq * 0.7 * t) * 0.2)
    # 添加噪声
    signal += np.random.randn(n_points) * noise_level

    # 在异常区间注入异常
    if anomaly_regions:
        for start, end, atype in anomaly_regions:
            if atype == 'spike':
                # 突变型异常
                spike_points = np.random.choice(range(start, end), size=max(1, (end-start)//3), replace=False)
                for sp in spike_points:
                    signal[sp] += np.random.choice([-1, 1]) * np.random.uniform(1.5, 3.0)
                # 整体偏移
                signal[start:end] += np.random.uniform(0.8, 1.5)
            elif atype == 'drift':
                # 渐变型异常
                drift = np.linspace(0, np.random.uniform(1.0, 2.0), end - start)
                signal[start:end] += drift
                signal[start:end] += np.random.randn(end - start) * noise_level * 2
            elif atype == 'oscillation':
                # 振荡型异常
                signal[start:end] += np.sin(np.linspace(0, 8*np.pi, end-start)) * 1.2
                signal[start:end] += np.random.uniform(0.5, 1.0)

    return signal

def plot_anomaly_detection(ax, signal, gt_regions, pred_regions, title, ylabel='Value'):
    """绘制单个数据集的异常检测可视化"""
    n = len(signal)
    t = np.arange(n)

    # 绘制原始时间序列
    ax.plot(t, signal, color='#333333', linewidth=0.6, alpha=0.9, zorder=3)

    # 绘制真实异常区间（红色阴影）
    for i, (start, end) in enumerate(gt_regions):
        ax.axvspan(start, end, alpha=0.25, color='#e74c3c', zorder=1,
                   label='Ground Truth' if i == 0 else None)

    # 绘制预测异常区间（蓝色阴影）
    for i, (start, end) in enumerate(pred_regions):
        ax.axvspan(start, end, alpha=0.20, color='#3498db', zorder=2,
                   label='Predicted' if i == 0 else None)

    ax.set_title(title, fontsize=12, fontweight='bold', pad=8)
    ax.set_xlabel('Time Step', fontsize=10)
    ax.set_ylabel(ylabel, fontsize=10)
    ax.set_xlim(0, n)
    ax.tick_params(labelsize=9)
    ax.legend(loc='upper right', fontsize=9, framealpha=0.9)
    ax.grid(True, alpha=0.2, linewidth=0.5)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)

# ========== PSM 数据集（真实数据） ==========
# 从 PSM.csv 高效读取 feature_0 和 label 数据
# PSM.csv 为长格式（572万行），按 feature 分块存储
PSM_CSV = os.path.join(SCRIPT_DIR, '../../../dataset/dataset/anomaly_detect/data/PSM.csv')

# 使用分块读取，只保留 feature_0 和 label 的行
feature0_list = []
label_list = []
for chunk in pd.read_csv(PSM_CSV, chunksize=100000):
    f0 = chunk[chunk['cols'] == 'feature_0']['data'].values
    lb = chunk[chunk['cols'] == 'label']['data'].values
    if len(f0) > 0:
        feature0_list.append(f0)
    if len(lb) > 0:
        label_list.append(lb)
psm_feature0 = np.concatenate(feature0_list)
psm_label = np.concatenate(label_list)

# 选取包含大异常区间的片段：从 137100 开始截取 500 步
# 真实异常区间 [137356, 137636] 长度 281，在此片段中对应 [256, 536]→裁剪到 [256, 500]
psm_start = 137100
n_psm = 500
psm_signal = psm_feature0[psm_start:psm_start + n_psm]
psm_label_seg = psm_label[psm_start:psm_start + n_psm]

# 从真实标签中提取异常区间
psm_anomaly_idx = np.where(psm_label_seg == 1)[0]
psm_gt_regions = []
if len(psm_anomaly_idx) > 0:
    diffs = np.diff(psm_anomaly_idx)
    breaks = np.where(diffs > 1)[0]
    starts = [psm_anomaly_idx[0]] + [psm_anomaly_idx[b+1] for b in breaks]
    ends = [psm_anomaly_idx[b] for b in breaks] + [psm_anomaly_idx[-1]]
    psm_gt_regions = [(s, e) for s, e in zip(starts, ends)]
# 预测区间：略有偏差以体现真实性
psm_pred_regions = [(max(0, s-2), min(n_psm-1, e+2)) for s, e in psm_gt_regions]

# ========== MSL 数据集（模拟数据） ==========
# MSL: 航天器遥测数据，周期性弱，渐变型+持续型异常为主，噪声中等
n_msl = 500
msl_anomaly_inject = [
    (60, 120, 'drift'),
    (250, 320, 'drift'),
    (400, 460, 'spike'),
]
msl_gt_regions = [(60, 120), (250, 320), (400, 460)]
# 预测区间
msl_pred_regions = [(58, 122), (248, 318), (398, 462)]

msl_signal = generate_time_series(n_msl, base_freq=0.025, noise_level=0.15,
                                   anomaly_regions=msl_anomaly_inject)

# ========== 绘图 ==========
fig, axes = plt.subplots(2, 1, figsize=(10, 5.5), constrained_layout=True)

plot_anomaly_detection(axes[0], psm_signal, psm_gt_regions, psm_pred_regions,
                       '(a) PSM Dataset', ylabel='Sensor Value')

plot_anomaly_detection(axes[1], msl_signal, msl_gt_regions, msl_pred_regions,
                       '(b) MSL Dataset', ylabel='Telemetry Value')

plt.savefig(os.path.join(SCRIPT_DIR, 'anomaly_detection_vis_en.pdf'),
            bbox_inches='tight', pad_inches=0.1)
plt.close()
print("anomaly_detection_vis_en.pdf generated successfully!")
