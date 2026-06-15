"""
生成多变量时间序列示意图
风格：白色背景、无坐标轴刻度、黑色边框、多条彩色曲线
用法: python generate_ts_figure.py
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')


def generate_random_walk(length, drift=0.0, volatility=1.0, seed=None):
    """生成带漂移的随机游走序列"""
    if seed is not None:
        rng = np.random.RandomState(seed)
    else:
        rng = np.random.RandomState()
    steps = rng.randn(length) * volatility + drift
    series = np.cumsum(steps)
    return series


def generate_ts_figure(output_path="figures/content/multivariate_ts.pdf",
                       num_vars=3,
                       length=200,
                       figsize=(4.5, 2.2),
                       colors=None,
                       linewidth=1.5,
                       vertical_spacing=3.0,
                       border_width=2.0,
                       dpi=300):
    """
    生成多变量时间序列示意图

    Args:
        output_path: 输出文件路径
        num_vars: 变量数量
        length: 序列长度
        figsize: 图片尺寸 (宽, 高)
        colors: 颜色列表
        linewidth: 线宽
        vertical_spacing: 曲线间垂直间距
        border_width: 边框线宽
        dpi: 输出分辨率
    """
    if colors is None:
        colors = ['#0000CD', '#006400', '#FF8C00']

    fig, ax = plt.subplots(1, 1, figsize=figsize)

    seeds = [42, 123, 7]
    for i in range(num_vars):
        seed = seeds[i] if i < len(seeds) else None
        series = generate_random_walk(length, drift=0.01, volatility=0.3, seed=seed)
        offset = (num_vars - 1 - i) * vertical_spacing
        color = colors[i % len(colors)]
        ax.plot(series + offset, color=color, linewidth=linewidth)

    ax.set_xticks([])
    ax.set_yticks([])

    for spine in ax.spines.values():
        spine.set_visible(True)
        spine.set_linewidth(border_width)
        spine.set_color('black')

    ax.set_facecolor('white')
    fig.patch.set_facecolor('white')

    plt.tight_layout(pad=0.3)
    plt.savefig(output_path, dpi=dpi, bbox_inches='tight',
                facecolor='white', edgecolor='none')
    plt.close()
    print(f"图片已保存到: {output_path}")


if __name__ == "__main__":
    import os
    os.makedirs("figures/content", exist_ok=True)

    generate_ts_figure(
        output_path="figures/content/multivariate_ts.pdf",
        num_vars=3,
        length=200,
    )

    generate_ts_figure(
        output_path="figures/content/multivariate_ts.png",
        num_vars=3,
        length=200,
    )
