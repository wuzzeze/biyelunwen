"""
生成预测结果示意图（用于论文模型架构图中的 Predictions 部分）
风格：白色背景、黑色边框、多条彩色波浪曲线、带 Value/Time 坐标轴标签
用法: python generate_prediction_figure.py
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

def generate_smooth_wave(length, num_components=5, seed=None):
    """生成平滑的波浪曲线（多个正弦波叠加）"""
    rng = np.random.RandomState(seed)
    time_axis = np.linspace(0, 4 * np.pi, length)
    signal = np.zeros(length)
    for _ in range(num_components):
        amplitude = rng.uniform(0.3, 1.0)
        frequency = rng.uniform(0.5, 3.0)
        phase = rng.uniform(0, 2 * np.pi)
        signal += amplitude * np.sin(frequency * time_axis + phase)
    return signal

def generate_prediction_figure(output_path="figures/content/predictions.pdf",
                               num_vars=3,
                               length=120,
                               figsize=(2.8, 2.2),
                               colors=None,
                               linewidth=1.2,
                               vertical_spacing=4.0,
                               border_width=2.0,
                               dpi=300):
    """
    生成预测结果示意图

    Args:
        output_path: 输出文件路径
        num_vars: 变量数量（曲线条数）
        length: 序列长度
        figsize: 图片尺寸 (宽, 高)
        colors: 颜色列表
        linewidth: 线宽
        vertical_spacing: 曲线间垂直间距
        border_width: 边框线宽
        dpi: 输出分辨率
    """
    if colors is None:
        colors = ['#C0392B', '#2980B9', '#27AE60']

    fig, ax = plt.subplots(1, 1, figsize=figsize)

    seeds = [10, 55, 88]
    for i in range(num_vars):
        seed = seeds[i] if i < len(seeds) else i * 17
        wave = generate_smooth_wave(length, num_components=4, seed=seed)
        offset = (num_vars - 1 - i) * vertical_spacing
        color = colors[i % len(colors)]
        ax.plot(wave + offset, color=color, linewidth=linewidth, alpha=0.85)

    ax.set_xticks([])
    ax.set_yticks([])

    ax.set_xlabel("Time", fontsize=11, fontweight='bold', labelpad=4)
    ax.set_ylabel("Value", fontsize=11, fontweight='bold', labelpad=4)

    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(border_width)
        spine.set_color('black')

    ax.set_facecolor('white')
    fig.patch.set_facecolor('white')

    plt.tight_layout(pad=0.5)
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"图片已保存到: {output_path}")

if __name__ == "__main__":
    import os
    os.makedirs("figures/content", exist_ok=True)

    generate_prediction_figure(
        output_path="figures/content/predictions.pdf",
    )

    generate_prediction_figure(
        output_path="figures/content/predictions.png",
    )
