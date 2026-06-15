#!/usr/bin/env python3
"""
第四章 时域分片 vs 频域分片 对比可视化
左列: 时域分片 (w/o FreqPatch)  —— 原始波形 + 时域 Patch 片段
右列: 频域分片 (FSSM-AD)        —— FFT 幅度谱 + 频带 Patch 片段
突出两种分片方式的差异: 时域 Patch 局部模式重复, 频域 Patch 结构差异明显

使用合成信号 (多频率叠加) 以获得更清晰的可视化效果
"""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import numpy as np

# ============ 字体配置（英文版） ============
import os
plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['Times New Roman'],
    'mathtext.fontset': 'stix',
    'axes.unicode_minus': False,
    'font.size': 10,
})

# ============ 参数 ============
SEQ_LEN = 96
PATCH_LEN = 16
PATCH_STRIDE = 16  # 无重叠, 方便展示
SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = SCRIPT_DIR

NUM_SHOW_PATCHES = 3

# ============ 合成信号 ============
np.random.seed(42)
t = np.arange(SEQ_LEN)
signal = (1.5 * np.sin(2 * np.pi * 3 * t / SEQ_LEN)
          + 0.8 * np.sin(2 * np.pi * 8 * t / SEQ_LEN)
          + 0.4 * np.sin(2 * np.pi * 20 * t / SEQ_LEN)
          + 0.2 * np.random.randn(SEQ_LEN))

# ============ 时域分片 ============
time_patches = []
t_indices = []
for i in range(0, SEQ_LEN - PATCH_LEN + 1, PATCH_STRIDE):
    time_patches.append(signal[i:i + PATCH_LEN])
    t_indices.append((i, i + PATCH_LEN))
num_time_patches = len(time_patches)

# ============ 频域分片 ============
freqs = np.fft.rfftfreq(SEQ_LEN, d=1.0)
fft_result = np.fft.rfft(signal)
freq_amp = np.abs(fft_result)
K = len(freq_amp)

freq_patches = []
f_indices = []
for i in range(0, K - PATCH_LEN + 1, PATCH_STRIDE):
    freq_patches.append(freq_amp[i:i + PATCH_LEN])
    f_indices.append((i, i + PATCH_LEN))
num_freq_patches = len(freq_patches)

show_t_idx = [0, num_time_patches // 2, num_time_patches - 1]
show_f_idx = [0, num_freq_patches // 2, num_freq_patches - 1]

# ============ 配色 ============
time_colors = ['#fdebd0', '#f5cba7']
freq_colors = ['#d4e6f1', '#eaf2f8']
time_patch_color = '#e67e22'
freq_patch_color = '#2980b9'
time_main_color = '#d35400'
freq_main_color = '#1a5276'

# ============ 绘图 ============
fig = plt.figure(figsize=(12, 5.5), dpi=150)

gs_main = gridspec.GridSpec(2, 2, height_ratios=[1.3, 1.0],
                            hspace=0.50, wspace=0.32, figure=fig)

# ---- 上左: 时域波形 + Patch 阴影 ----
ax_time = fig.add_subplot(gs_main[0, 0])
ax_time.plot(t, signal, color=time_main_color, linewidth=1.3, zorder=5)

for idx, (s, e) in enumerate(t_indices):
    color = time_colors[idx % 2]
    ax_time.axvspan(s, e, alpha=0.45, color=color, zorder=1)

ymax = signal.max() + 0.4
for si in show_t_idx:
    s, e = t_indices[si]
    mid = (s + e) / 2
    ax_time.text(mid, ymax, f'$T_{{{si+1}}}$',
                 ha='center', va='top', fontsize=9, fontweight='bold',
                 color=time_main_color)

ax_time.set_xlabel('Time Step', fontsize=11)
ax_time.set_ylabel('Value', fontsize=11)
ax_time.set_title('(a) Time-domain Patching', fontsize=12, fontweight='bold',
                  color=time_main_color, pad=8)
ax_time.spines['top'].set_visible(False)
ax_time.spines['right'].set_visible(False)
ax_time.grid(True, alpha=0.2)
ax_time.set_xlim(0, SEQ_LEN)

# ---- 上右: 频域频谱 + Patch 阴影 ----
ax_freq = fig.add_subplot(gs_main[0, 1])
ax_freq.plot(freqs[1:], freq_amp[1:], color=freq_main_color, linewidth=1.3, zorder=5)
ax_freq.fill_between(freqs[1:], freq_amp[1:], alpha=0.08, color=freq_main_color)

for idx, (s, e) in enumerate(f_indices):
    f_s = freqs[max(s, 1)]
    f_e = freqs[min(e, K - 1)]
    color = freq_colors[idx % 2]
    ax_freq.axvspan(f_s, f_e, alpha=0.45, color=color, zorder=1)

amp_max = freq_amp[1:].max()
for si in show_f_idx:
    s, e = f_indices[si]
    f_s = freqs[max(s, 1)]
    f_e = freqs[min(e, K - 1)]
    mid = (f_s + f_e) / 2
    ax_freq.text(mid, amp_max * 1.08, f'$F_{{{si+1}}}$',
                 ha='center', va='bottom', fontsize=9, fontweight='bold',
                 color=freq_main_color)

ax_freq.set_xlabel('Frequency', fontsize=11)
ax_freq.set_ylabel('Amplitude', fontsize=11)
ax_freq.set_title('(b) Frequency-domain Patching', fontsize=12, fontweight='bold',
                  color=freq_main_color, pad=8)
ax_freq.set_xlim(freqs[1], freqs[-1])
ax_freq.spines['top'].set_visible(False)
ax_freq.spines['right'].set_visible(False)
ax_freq.grid(True, alpha=0.2)

# ---- 下左: 时域 Patches ----
gs_tp = gridspec.GridSpecFromSubplotSpec(1, 3, subplot_spec=gs_main[1, 0], wspace=0.35)
for plot_idx, si in enumerate(show_t_idx):
    ax = fig.add_subplot(gs_tp[0, plot_idx])
    patch_data = time_patches[si]
    s, e = t_indices[si]
    x = np.arange(PATCH_LEN)
    ax.plot(x, patch_data, color=time_patch_color, linewidth=1.5)
    ax.fill_between(x, patch_data, alpha=0.15, color=time_patch_color)
    ax.set_title(f'$T_{{{si+1}}}$ [{s}:{e}]', fontsize=9, fontweight='bold',
                color=time_main_color)
    ax.tick_params(labelsize=7)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    if plot_idx == 0:
        ax.set_ylabel('Value', fontsize=8)

# ---- 下右: 频域 Patches ----
gs_fp = gridspec.GridSpecFromSubplotSpec(1, 3, subplot_spec=gs_main[1, 1], wspace=0.35)
for plot_idx, si in enumerate(show_f_idx):
    ax = fig.add_subplot(gs_fp[0, plot_idx])
    patch_data = freq_patches[si]
    s, e = f_indices[si]
    x = np.arange(PATCH_LEN)
    ax.bar(x, patch_data, color=freq_patch_color, alpha=0.7, width=0.8)
    f_s = freqs[max(s, 0)]
    f_e = freqs[min(e - 1, K - 1)]
    ax.set_title(f'$F_{{{si+1}}}$ [f={f_s:.2f}\u2013{f_e:.2f}]', fontsize=9,
                fontweight='bold', color=freq_main_color)
    ax.tick_params(labelsize=7)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    if plot_idx == 0:
        ax.set_ylabel('Amplitude', fontsize=8)

plt.savefig(f'{OUT_DIR}/freq_patching_vis_en.pdf', format='pdf',
            bbox_inches='tight', pad_inches=0.12)
plt.close()
print("[OK] freq_patching_vis_en.pdf generated successfully!")
