"""
为答辩PPT第4页"研究背景"生成两张概念示意图：
  1) bg_mts.png        : 多变量时间序列波形示意（呼应"应用价值/海量多变量序列"）
  2) bg_two_tasks.png  : 预测 vs 异常检测 对比示意（呼应"两大核心任务"）
风格对齐东南大学主题色（绿/黄）与论文字体。
"""
import os
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch

plt.rcParams.update({
    'font.family': 'serif',
    'font.serif': ['STSong', 'Songti SC', 'SimSun', 'Times New Roman'],
    'mathtext.fontset': 'stix',
    'axes.unicode_minus': False,
})

OUT_DIR = os.path.join(os.path.dirname(__file__), 'figures')
os.makedirs(OUT_DIR, exist_ok=True)

# 东南大学主题色
SEU_GREEN = '#3a5f3a'
SEU_GOLD = '#d4a017'
COLORS = ['#3a5f3a', '#d4a017', '#5b8db8', '#b5651d']
RED = '#c0392b'


def gen_mts():
    """多变量时间序列波形示意：多领域多条曲线叠加"""
    fig, ax = plt.subplots(figsize=(4.2, 3.6), dpi=200)
    rng = np.random.default_rng(7)
    t = np.linspace(0, 4 * np.pi, 400)
    labels = ['气象', '电力', '交通', '工业']
    offsets = [3.0, 2.0, 1.0, 0.0]
    for i, (lab, off) in enumerate(zip(labels, offsets)):
        base = np.sin(t * (0.8 + 0.25 * i) + i) * 0.35
        trend = 0.05 * t * (0.4 if i % 2 else -0.3)
        noise = rng.normal(0, 0.04, t.size)
        y = base + 0.1 * np.sin(t * 3 + i) + trend + noise + off
        ax.plot(t, y, color=COLORS[i], lw=1.6, label=lab)

    ax.set_xlim(t.min(), t.max())
    ax.set_yticks([])
    ax.set_xticks([])
    ax.set_xlabel('时间', fontsize=12, color='#333')
    ax.set_ylabel('多个变量', fontsize=12, color='#333')
    ax.legend(loc='upper center', bbox_to_anchor=(0.5, 1.13), ncol=4,
              frameon=False, fontsize=10, handlelength=1.2, columnspacing=1.0)
    for spine in ['top', 'right']:
        ax.spines[spine].set_visible(False)
    for spine in ['left', 'bottom']:
        ax.spines[spine].set_color('#888')
    fig.tight_layout()
    path = os.path.join(OUT_DIR, 'bg_mts.png')
    fig.savefig(path, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', path)


def gen_two_tasks():
    """预测 vs 异常检测 对比示意：左预测(虚线外推) 右异常(红点标注)"""
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(4.6, 3.2), dpi=200)
    rng = np.random.default_rng(11)

    # 左：预测
    t = np.linspace(0, 10, 120)
    split = 80
    y = np.sin(t * 1.1) * 0.6 + 0.15 * np.sin(t * 3)
    y_hist = y.copy()
    y_hist[:split] += rng.normal(0, 0.03, split)
    ax1.plot(t[:split], y_hist[:split], color=SEU_GREEN, lw=1.8, label='历史观测')
    ax1.plot(t[split - 1:], y[split - 1:], color=SEU_GOLD, lw=1.8, ls='--', label='预测未来')
    ax1.axvline(t[split - 1], color='#aaa', lw=1.0, ls=':')
    ax1.set_title('预测', fontsize=13, color=SEU_GREEN, pad=6)
    ax1.set_xticks([])
    ax1.set_yticks([])
    ax1.legend(loc='lower left', frameon=False, fontsize=8.5, handlelength=1.4)
    ax1.text(0.5, -0.12, '刻画正常演化规律', transform=ax1.transAxes,
             ha='center', va='top', fontsize=9.5, color='#555')

    # 右：异常检测
    t2 = np.linspace(0, 10, 160)
    y2 = np.sin(t2 * 1.0) * 0.5 + rng.normal(0, 0.04, t2.size)
    anom_idx = [55, 56, 57, 110, 111]
    y2[anom_idx] += np.array([0.9, 1.1, 0.85, -0.9, -1.0])
    ax2.plot(t2, y2, color=SEU_GREEN, lw=1.6)
    ax2.scatter(t2[anom_idx], y2[anom_idx], color=RED, s=45, zorder=5,
                edgecolors='white', linewidths=0.8, label='异常点')
    ax2.set_title('异常检测', fontsize=13, color=RED, pad=6)
    ax2.set_xticks([])
    ax2.set_yticks([])
    ax2.legend(loc='lower left', frameon=False, fontsize=8.5, handlelength=1.0)
    ax2.text(0.5, -0.12, '识别偏离正常的事件', transform=ax2.transAxes,
             ha='center', va='top', fontsize=9.5, color='#555')

    for ax in (ax1, ax2):
        for spine in ['top', 'right']:
            ax.spines[spine].set_visible(False)
        for spine in ['left', 'bottom']:
            ax.spines[spine].set_color('#888')

    fig.tight_layout()
    path = os.path.join(OUT_DIR, 'bg_two_tasks.png')
    fig.savefig(path, dpi=200, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    print('saved', path)


if __name__ == '__main__':
    gen_mts()
    gen_two_tasks()
