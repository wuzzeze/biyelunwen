"""
生成相似度矩阵热力图示意图（用于论文模型架构图中 SSE 的马氏距离相似度矩阵）
风格：与 generate_ts_figure.py 保持一致
    - 白色背景、黑色边框
    - 正方形热力图，无坐标轴刻度
    - 颜色深浅表示相似度高低
用法: python generate_heatmap_figure.py
"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib
matplotlib.use('Agg')

def generate_similarity_matrix(n_vars=7, seed=42):
    """生成模拟的相似度矩阵（对称、对角线为0、其余为0~1的相似度）"""
    rng = np.random.RandomState(seed)
    # 生成随机对称矩阵
    raw = rng.rand(n_vars, n_vars)
    similarity = (raw + raw.T) / 2.0
    # 对角线设为0（自身不连接，和代码逻辑一致）
    np.fill_diagonal(similarity, 0.0)
    # 让部分变量之间有较高相似度（更真实）
    # 变量0和1高相似
    similarity[0, 1] = similarity[1, 0] = 0.92
    # 变量2和3高相似
    similarity[2, 3] = similarity[3, 2] = 0.85
    # 变量4和5高相似
    similarity[4, 5] = similarity[5, 4] = 0.88
    # 变量0和6中等相似
    similarity[0, 6] = similarity[6, 0] = 0.55
    return similarity

def generate_heatmap_figure(output_path="figures/content/similarity_heatmap.pdf",
                            n_vars=7,
                            figsize=(2.5, 2.5),
                            border_width=2.0,
                            dpi=300):
    """
    生成相似度矩阵热力图

    Args:
        output_path: 输出文件路径
        n_vars: 变量数量（矩阵大小 N×N）
        figsize: 图片尺寸（正方形）
        border_width: 边框线宽
        dpi: 输出分辨率
    """
    similarity = generate_similarity_matrix(n_vars=n_vars)

    fig, ax = plt.subplots(1, 1, figsize=figsize)

    # 使用蓝色系渐变色，和整体配色协调
    cmap = plt.cm.Blues
    im = ax.imshow(similarity, cmap=cmap, vmin=0, vmax=1,
                   interpolation='nearest', aspect='equal')

    # 画网格线，让每个格子清晰可见
    for i in range(n_vars + 1):
        ax.axhline(y=i - 0.5, color='white', linewidth=1.5)
        ax.axvline(x=i - 0.5, color='white', linewidth=1.5)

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

    generate_heatmap_figure(
        output_path="figures/content/similarity_heatmap.pdf",
    )

    generate_heatmap_figure(
        output_path="figures/content/similarity_heatmap.png",
    )
