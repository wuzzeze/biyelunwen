#!/usr/bin/env python3
"""
第三章 频谱相似度可视化 - 三合一布局
参考 Figure 7 (DUET/CATCH 论文) 风格:
  上左: ETTh1 的 7 通道原始时间序列波形
  上右: 7×7 稀疏频谱相似度矩阵 (深蓝色系 + 标注数值)
  下方: 7 个子图, 每个通道的 rFFT 幅度谱
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np
import pandas as pd

# ============ 字体配置（英文版） ============
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman'],
    'mathtext.fontset': 'stix',
    'axes.unicode_minus': False,
    'font.size': 10,
})

# ============ 数据加载 ============
import os
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_PATH = os.path.join(SCRIPT_DIR, '../../../dataset/ETTh1.csv')
OUT_DIR = SCRIPT_DIR

df = pd.read_csv(DATA_PATH)
var_names = ['HUFL', 'HULL', 'MUFL', 'MULL', 'LUFL', 'LULL', 'OT']
labels = ['C1', 'C2', 'C3', 'C4', 'C5', 'C6', 'C7']
N = len(var_names)
SEQ_LEN = 96

# 取测试集的一个 sample (ETT 标准划分 12:4:4, 测试集从 80% 处开始)
test_start = int(len(df) * 0.8)
sample_data = df[var_names].values[test_start:test_start + SEQ_LEN]  # [96, 7]

# ============ 通道颜色 ============
channel_colors = [
    '#1f77b4',  # C1 蓝
    '#ff7f0e',  # C2 橙
    '#2ca02c',  # C3 绿
    '#d62728',  # C4 红
    '#9467bd',  # C5 紫
    '#8c564b',  # C6 棕
    '#e377c2',  # C7 粉
]

# ============ 计算频谱相似度 ============
# 1) 各通道 rFFT 幅度谱
spectra = []
for i in range(N):
    sig = sample_data[:, i]
    freq_amp = np.abs(np.fft.rfft(sig))
    spectra.append(freq_amp)
spectra = np.array(spectra)  # [7, K]

# 2) L2 归一化
norms = np.linalg.norm(spectra, axis=1, keepdims=True) + 1e-8
spectra_normed = spectra / norms

# 3) 余弦相似度矩阵
cos_sim = spectra_normed @ spectra_normed.T  # [7, 7]

# 4) 稀疏化: 每行保留 top-3 (含自身), 其余置零
TOP_K = 3
sparse_sim = np.zeros_like(cos_sim)
for i in range(N):
    row = cos_sim[i].copy()
    topk_idx = np.argsort(row)[-TOP_K:]
    for j in topk_idx:
        sparse_sim[i, j] = row[j]

# 5) 行归一化 (softmax 风格: 按行求和归一化)
row_sums = sparse_sim.sum(axis=1, keepdims=True)
row_sums = np.where(row_sums == 0, 1, row_sums)
sparse_sim_normed = sparse_sim / row_sums

# ============ 绘图 ============
fig = plt.figure(figsize=(14, 8), dpi=150)

# 使用 GridSpec: 上方占 55%, 下方占 45%
gs_main = gridspec.GridSpec(2, 1, height_ratios=[1.2, 0.8], hspace=0.35, figure=fig)

# 上方: 左右两个子图
gs_top = gridspec.GridSpecFromSubplotSpec(1, 2, subplot_spec=gs_main[0],
                                          width_ratios=[1, 1], wspace=0.25)

# ---- 上左: 多通道波形 ----
ax_wave = fig.add_subplot(gs_top[0])
t = np.arange(SEQ_LEN)
for i in range(N):
    ax_wave.plot(t, sample_data[:, i], color=channel_colors[i],
                 linewidth=1.2, label=f'{labels[i]}', alpha=0.85)
ax_wave.set_xlabel('Time Step', fontsize=11)
ax_wave.set_ylabel('Value', fontsize=11)
ax_wave.set_title('ETTh1 Seven-Channel Time Series', fontsize=13, fontweight='bold')
ax_wave.legend(loc='upper left', fontsize=8, ncol=4, frameon=True,
               fancybox=True, edgecolor='#ccc')
ax_wave.grid(True, alpha=0.3)
ax_wave.spines['top'].set_visible(False)
ax_wave.spines['right'].set_visible(False)

# ---- 上右: 稀疏频谱相似度矩阵 ----
ax_mat = fig.add_subplot(gs_top[1])
im = ax_mat.imshow(sparse_sim_normed, cmap='Blues', aspect='equal',
                   vmin=0, vmax=sparse_sim_normed.max())

# 标注数值
for i in range(N):
    for j in range(N):
        val = sparse_sim_normed[i, j]
        if val > 0:
            text_color = 'white' if val > 0.4 else 'black'
            ax_mat.text(j, i, f'{val:.3f}', ha='center', va='center',
                       fontsize=9, fontweight='bold', color=text_color)
        else:
            ax_mat.text(j, i, '0', ha='center', va='center',
                       fontsize=9, color='#999')

ax_mat.set_xticks(range(N))
ax_mat.set_yticks(range(N))
ax_mat.set_xticklabels(labels, fontsize=10)
ax_mat.set_yticklabels(labels, fontsize=10)
ax_mat.set_title('Masked Spectral Similarity Matrix', fontsize=13, fontweight='bold')

# colorbar
cbar = fig.colorbar(im, ax=ax_mat, fraction=0.046, pad=0.04)
cbar.ax.tick_params(labelsize=8)

# 在左侧中间添加 rFFT 箭头标注
fig.text(0.50, 0.48, 'rFFT', fontsize=12, fontweight='bold',
         ha='center', va='center',
         bbox=dict(boxstyle='rarrow,pad=0.3', facecolor='white',
                   edgecolor='#333', linewidth=1.5))

# ---- 下方: 7 个频谱子图 ----
gs_bottom = gridspec.GridSpecFromSubplotSpec(1, N, subplot_spec=gs_main[1],
                                              wspace=0.35)

freqs = np.fft.rfftfreq(SEQ_LEN, d=1.0)
for i in range(N):
    ax_spec = fig.add_subplot(gs_bottom[i])
    amp = spectra[i]
    ax_spec.plot(freqs[1:], amp[1:], color=channel_colors[i], linewidth=1.0)
    ax_spec.fill_between(freqs[1:], amp[1:], alpha=0.15, color=channel_colors[i])

    # 标记主频率峰值 (最大的那个)
    peak_idx = np.argmax(amp[1:]) + 1
    ax_spec.plot(freqs[peak_idx], amp[peak_idx], 'o',
                 color=channel_colors[i], markersize=5, zorder=5)

    ax_spec.set_title(f'{labels[i]}', fontsize=10, fontweight='bold',
                     color=channel_colors[i])
    ax_spec.set_xlabel('Frequency', fontsize=8)
    if i == 0:
        ax_spec.set_ylabel('Amplitude', fontsize=8)
    ax_spec.tick_params(labelsize=7)
    ax_spec.spines['top'].set_visible(False)
    ax_spec.spines['right'].set_visible(False)
    ax_spec.set_xlim(0, freqs[-1])

plt.savefig(f'{OUT_DIR}/spectral_similarity_vis_en.pdf', format='pdf',
            bbox_inches='tight', pad_inches=0.15)
plt.close()
print("spectral_similarity_vis_en.pdf generated successfully!")
