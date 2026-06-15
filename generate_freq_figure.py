"""
生成频域频谱示意图（用于论文模型架构图中 SSE 的 FFT 后示意）
风格：与 generate_ts_figure.py 保持一致
    - 白色背景、黑色边框、无坐标轴刻度
    - 多条彩色曲线（频谱包络）
    - 尺寸和线宽一致
用法: python generate_freq_figure.py
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

def generate_spectrum(length, num_peaks=4, seed=None):
    """生成模拟频谱包络（多个高斯峰叠加）"""
    rng = np.random.RandomState(seed)
    freq_axis = np.linspace(0, 1, length)
    spectrum = np.zeros(length)
    for _ in range(num_peaks):
        center = rng.uniform(0.05, 0.85)
        width = rng.uniform(0.03, 0.12)
        height = rng.uniform(0.3, 1.0)
        spectrum += height * np.exp(-0.5 * ((freq_axis - center) / width) ** 2)
    # 加一点基底噪声
    spectrum += rng.rand(length) * 0.08
    return spectrum

def generate_freq_figure(output_path="figures/content/frequency_spectrum.pdf",
                         num_vars=3,
                         length=100,
                         figsize=(4.5, 2.2),
                         colors=None,
                         linewidth=1.5,
                         vertical_spacing=1.8,
                         border_width=2.0,
                         dpi=300):
    """
    生成频域频谱示意图

    Args:
        output_path: 输出文件路径
        num_vars: 变量数量（曲线条数）
        length: 频谱点数
        figsize: 图片尺寸 (宽, 高)，与时域图一致
        colors: 颜色列表，与时域图一致
        linewidth: 线宽，与时域图一致
        vertical_spacing: 曲线间垂直间距
        border_width: 边框线宽，与时域图一致
        dpi: 输出分辨率
    """
    if colors is None:
        colors = ['#0000CD', '#006400', '#FF8C00']

    fig, ax = plt.subplots(1, 1, figsize=figsize)

    seeds = [31, 77, 53]
    for i in range(num_vars):
        seed = seeds[i] if i < len(seeds) else i * 13
        spectrum = generate_spectrum(length, num_peaks=4, seed=seed)
        offset = (num_vars - 1 - i) * vertical_spacing
        color = colors[i % len(colors)]
        ax.fill_between(range(length), offset, spectrum + offset,
                        color=color, alpha=0.15)
        ax.plot(spectrum + offset, color=color, linewidth=linewidth)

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

    generate_freq_figure(
        output_path="figures/content/frequency_spectrum.pdf",
    )

    generate_freq_figure(
        output_path="figures/content/frequency_spectrum.png",
    )
