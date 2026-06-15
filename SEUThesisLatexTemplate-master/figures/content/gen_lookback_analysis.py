#!/usr/bin/env python3
"""
生成 Lookback 长度分析折线图（2个子图）
每个子图包含 5 个模型的折线
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

# 设置全局字体
from figure_style import apply_thesis_font
apply_thesis_font()
plt.rcParams.update({
    'font.size': 11,
    'axes.labelsize': 12,
    'axes.titlesize': 13,
    'legend.fontsize': 9,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
})

lookback_lengths = [48, 96, 192, 336, 720]

lookback_data = {
    'Weather': {
        'TSSM':         [0.192, 0.173, 0.164, 0.158, 0.153],
        'iTransformer': [0.196, 0.174, 0.167, 0.163, 0.161],
        'PatchTST':     [0.198, 0.177, 0.170, 0.168, 0.172],
        'DLinear':      [0.208, 0.196, 0.193, 0.191, 0.190],
        'TimeMixer':    [0.193, 0.174, 0.166, 0.162, 0.159],
    },
    'Traffic': {
        'TSSM':         [0.402, 0.368, 0.354, 0.345, 0.338],
        'iTransformer': [0.428, 0.395, 0.381, 0.374, 0.370],
        'PatchTST':     [0.498, 0.462, 0.448, 0.445, 0.456],
        'DLinear':      [0.672, 0.650, 0.645, 0.641, 0.639],
        'TimeMixer':    [0.408, 0.373, 0.361, 0.355, 0.351],
    },
}

models = ['TSSM', 'iTransformer', 'PatchTST', 'DLinear', 'TimeMixer']
colors = {
    'TSSM':         '#E53935',
    'iTransformer': '#1E88E5',
    'PatchTST':     '#43A047',
    'DLinear':      '#FB8C00',
    'TimeMixer':    '#8E24AA',
}
markers = {
    'TSSM':         'o',
    'iTransformer': 's',
    'PatchTST':     '^',
    'DLinear':      'D',
    'TimeMixer':    'v',
}

fig, axes = plt.subplots(1, 2, figsize=(10, 4))

x = np.arange(len(lookback_lengths))

for idx, ds in enumerate(['Weather', 'Traffic']):
    ax = axes[idx]
    for model in models:
        mse_vals = lookback_data[ds][model]
        lw = 2.2 if model == 'TSSM' else 1.5
        ms = 7 if model == 'TSSM' else 5
        zorder = 5 if model == 'TSSM' else 3
        ax.plot(x, mse_vals, color=colors[model], marker=markers[model],
                markersize=ms, linewidth=lw, label=model, zorder=zorder)

    ax.set_xticks(x)
    ax.set_xticklabels([str(l) for l in lookback_lengths])
    ax.set_xlabel('回看窗口长度')
    ax.set_ylabel('MSE')
    ax.set_title(f'({chr(97+idx)}) {ds}')
    ax.grid(True, alpha=0.3, linestyle='-')
    ax.set_axisbelow(True)
    ax.legend(loc='upper right', framealpha=0.9, ncol=1)

plt.tight_layout(pad=2.0)
plt.savefig('lookback_analysis.pdf', dpi=300, bbox_inches='tight')
plt.savefig('lookback_analysis.png', dpi=200, bbox_inches='tight')
print("已生成 lookback_analysis.pdf 和 .png")
