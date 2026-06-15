"""
根据原始数据集生成频率稳定性分析图

- 对每个数据集 (Weather, ETTh1, ETTh2, ETTm1, ETTm2, ECL, Traffic)
  计算频率稳定性度量 S_{k,n} = mu_{k,n} / (sigma_{k,n} + eps)
- 打印各数据集的平均 S 作为稳定性指标（S 越小，非平稳性越强）
- 默认为 Weather 数据集生成一张频率稳定性热力图，用于论文第四章插图

用法（建议在项目根目录且激活 .venv 后执行）:
    python generate_freq_stability_figure.py
"""

import os
import numpy as np
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt


DATASETS = {
    "Weather": "dataset/weather.csv",
    "ETTh1": "dataset/ETTh1.csv",
    "ETTh2": "dataset/ETTh2.csv",
    "ETTm1": "dataset/ETTm1.csv",
    "ETTm2": "dataset/ETTm2.csv",
    "ECL": "dataset/electricity.csv",
    "Traffic": "dataset/traffic.csv",
}


def load_values(csv_path: str) -> np.ndarray:
    """从原始 csv 中读取数值部分

    假设第一列为时间戳，从第二列开始为数值变量。
    """

    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"未找到数据文件: {csv_path}")

    # 使用 genfromtxt 读取，跳过表头
    data = np.genfromtxt(csv_path, delimiter=",", skip_header=1)
    if data.ndim == 1:
        data = data[None, :]
    # 丢弃第一列时间戳
    values = data[:, 1:]
    return values


def compute_stability(values: np.ndarray, seq_len: int = 96):
    """按照 FreqNorm 定义近似计算频率稳定性度量 S

    - 将长序列按窗口长度 seq_len 切分为若干样本
    - 对每个样本做 rFFT，得到振幅谱
    - 在样本维度上统计均值 mu 和标准差 sigma
    - 返回 S[k, n] = mu / (sigma + eps)
    """

    T, N = values.shape
    num_samples = T // seq_len
    if num_samples < 2:
        raise ValueError(
            f"数据长度 {T} 太短，无法按窗口 {seq_len} 切分出有效样本数"
        )

    trimmed = values[: num_samples * seq_len]
    x = trimmed.reshape(num_samples, seq_len, N)  # [M, L, N]

    # rFFT: 沿时间维度
    freq = np.fft.rfft(x, axis=1)  # [M, K, N]
    amplitude = np.abs(freq)  # [M, K, N]

    mu = amplitude.mean(axis=0)  # [K, N]
    sigma = amplitude.std(axis=0)  # [K, N]
    eps = 1e-8
    S = mu / (sigma + eps)
    return S  # [K, N]


def summarize_stability(S: np.ndarray) -> float:
    """返回平均稳定性指标，值越小表示整体越不稳定"""

    return float(S.mean())


def plot_stability_heatmap(S: np.ndarray, dataset: str, output_path: str):
    """绘制频率稳定性热力图

    - 横轴：频率索引 k
    - 纵轴：通道索引 n
    - 颜色：稳定性 S_{k,n}
    """

    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    K, N = S.shape
    fig, ax = plt.subplots(1, 1, figsize=(4.5, 3.0))

    # 为了避免极少数极大值主导颜色范围，这里对 S 进行裁剪
    vmin = 0.0
    vmax = float(np.percentile(S, 95))
    if vmax <= vmin + 1e-6:
        vmax = float(S.max()) if S.max() > 0 else 1.0
    S_vis = np.clip(S, vmin, vmax)

    im = ax.imshow(
        S_vis.T,
        aspect="auto",
        origin="lower",
        cmap=plt.cm.YlOrRd,
        vmin=vmin,
        vmax=vmax,
    )

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label("Frequency Stability $S_{k,n}$", fontsize=11)

    ax.set_xlabel("Frequency index $k$", fontsize=11)
    ax.set_ylabel("Channel index $n$", fontsize=11)
    ax.set_title(f"{dataset}: Frequency Stability Map", fontsize=12)

    ax.tick_params(axis="both", labelsize=8)

    plt.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close(fig)
    print(f"[SAVED] 频率稳定性热力图: {output_path}")


def main(target_dataset: str = "Weather"):
    print("====== 频率稳定性概览（S 越小非平稳性越强） ======")
    stability_scores = {}

    for name, path in DATASETS.items():
        try:
            values = load_values(path)
            S = compute_stability(values, seq_len=96)
            score = summarize_stability(S)
            stability_scores[name] = (score, S)
            print(f"{name:8s}: mean S = {score:.4f}")
        except Exception as e:
            print(f"{name:8s}: 计算失败 ({e})")

    # 选出平均 S 最小的数据集
    valid_items = {k: v for k, v in stability_scores.items()}
    if not valid_items:
        raise RuntimeError("未能成功计算任何数据集的频率稳定性")

    best_dataset = min(valid_items.items(), key=lambda kv: kv[1][0])[0]
    best_score = valid_items[best_dataset][0]
    print(
        f"\n[INFO] 平均稳定性最低的数据集（非平稳性最强）: "
        f"{best_dataset} (mean S = {best_score:.4f})"
    )

    # 默认仍按 Weather 生成论文第四章的图，但会打印出上面的比较供分析使用
    if target_dataset not in stability_scores:
        print(
            f"[WARN] 目标数据集 {target_dataset} 频率稳定性计算失败，"
            f"改为使用 {best_dataset} 生成图像"
        )
        target_dataset = best_dataset

    S_target = stability_scores[target_dataset][1]
    output_pdf = os.path.join(
        "figures", "content", f"freq_stability_{target_dataset.lower()}.pdf"
    )
    plot_stability_heatmap(S_target, target_dataset, output_pdf)


if __name__ == "__main__":
    main(target_dataset="Weather")
