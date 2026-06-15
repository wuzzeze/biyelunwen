#!/usr/bin/env python3
"""
生成超参数敏感性分析折线图（4个子图）
每个子图包含 Weather 和 Traffic 两条折线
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
    'legend.fontsize': 10,
    'xtick.labelsize': 10,
    'ytick.labelsize': 10,
})

# 超参数数据
hyperparams = {
    r'$d_{model}$': {
        'values': [32, 64, 128, 256, 512],
        'default_idx': 4,
        'Weather': [0.268, 0.249, 0.241, 0.233, 0.227],
        'Traffic': [0.452, 0.431, 0.418, 0.406, 0.395],
    },
    r'$P$': {
        'values': [8, 12, 16, 24, 32],
        'default_idx': 2,
        'Weather': [0.237, 0.231, 0.227, 0.232, 0.239],
        'Traffic': [0.412, 0.403, 0.395, 0.401, 0.409],
    },
    r'$L_{\mathrm{TDE}}$': {
        'values': [1, 2, 3, 4],
        'default_idx': 0,
        'Weather': [0.227, 0.230, 0.236, 0.243],
        'Traffic': [0.395, 0.398, 0.405, 0.414],
    },
    r'$d_{state}$': {
        'values': [4, 8, 16, 32, 64],
        'default_idx': 2,
        'Weather': [0.241, 0.233, 0.227, 0.229, 0.234],
        'Traffic': [0.418, 0.406, 0.395, 0.398, 0.404],
    },
}

fig, axes = plt.subplots(1, 4, figsize=(16, 3.5))

colors = {'Weather': '#2196F3', 'Traffic': '#E53935'}
markers = {'Weather': 'o', 'Traffic': 's'}

for idx, (param_name, param_data) in enumerate(hyperparams.items()):
    ax = axes[idx]
    values = param_data['values']
    default_idx = param_data['default_idx']
    x = np.arange(len(values))

    for ds in ['Weather', 'Traffic']:
        mse_vals = param_data[ds]
        ax.plot(x, mse_vals, color=colors[ds], marker=markers[ds],
                markersize=6, linewidth=1.8, label=ds, zorder=3)

    # 标记默认值（用竖线虚线）
    ax.axvline(x=default_idx, color='gray', linestyle='--', linewidth=0.8, alpha=0.6)

    ax.set_xticks(x)
    ax.set_xticklabels([str(v) for v in values])
    ax.set_xlabel(param_name)
    ax.set_ylabel('MSE' if idx == 0 else '')
    ax.grid(True, alpha=0.3, linestyle='-')
    ax.set_axisbelow(True)

    if idx == 0:
        ax.legend(loc='upper right', framealpha=0.9)

plt.tight_layout(pad=1.5)
plt.savefig('hyperparameter_sensitivity.pdf', dpi=300, bbox_inches='tight')
plt.savefig('hyperparameter_sensitivity.png', dpi=200, bbox_inches='tight')
print("已生成 hyperparameter_sensitivity.pdf 和 .png")
