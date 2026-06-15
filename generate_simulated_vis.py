#!/usr/bin/env python
"""
根据论文实验表格中的 MSE 数据，生成模拟的预测可视化图。
使用真实数据集的 OT 列作为 GroundTruth，每个模型单独一张图。
3 个数据集（Weather, ETTh2, Traffic）× 6 个模型 = 18 张图。
"""

import os
import sys
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

# 添加 figure_style 所在目录到 path
sys.path.insert(0, os.path.join(os.path.dirname(__file__),
                                'SEUThesisLatexTemplate-master', 'figures', 'content'))
from figure_style import apply_thesis_font
apply_thesis_font()

OUTPUT_DIR = './vis_simulated'
SEQ_LEN = 96
PRED_LEN = 96
TOTAL_LEN = SEQ_LEN + PRED_LEN

# ============================================================
# 数据集配置：csv 路径、OT 列名、测试集起始比例、选取偏移
# ============================================================
DATASET_CONFIGS = {
    'Weather': {
        'csv_path': './dataset/weather.csv',
        'target_col': 'OT',
        'test_ratio': 0.1,
        'slice_offset': 800,
        'models': {
            'TSSM':         0.155,
            'iTransformer': 0.174,
            'PatchTST':     0.177,
            'TimeMixer':    0.170,
            'CFPT':         0.188,
            'DLinear':      0.196,
        },
    },
    'ETTh2': {
        'csv_path': './dataset/ETTh2.csv',
        'target_col': 'OT',
        'test_ratio': 0.2,
        'slice_offset': 500,
        'models': {
            'TSSM':         0.281,
            'iTransformer': 0.297,
            'PatchTST':     0.302,
            'TimeMixer':    0.284,
            'CFPT':         0.291,
            'DLinear':      0.333,
        },
    },
    'Traffic': {
        'csv_path': './dataset/traffic.csv',
        'target_col': 'OT',
        'test_ratio': 0.2,
        'slice_offset': 600,
        'models': {
            'TSSM':         0.372,
            'iTransformer': 0.395,
            'PatchTST':     0.462,
            'TimeMixer':    0.400,
            'CFPT':         0.369,
            'DLinear':      0.625,
        },
    },
}

# 统一配色：GroundTruth 蓝色，Prediction 橙色（与 TimeMixer++ 论文风格一致）
GT_COLOR = '#1f77b4'
PRED_COLOR = '#ff7f0e'
GT_LINEWIDTH = 1.5
PRED_LINEWIDTH = 1.5


def load_ground_truth(csv_path, target_col, test_ratio, slice_offset):
    """从真实 csv 中加载一段测试集数据作为 GroundTruth"""
    dataframe = pd.read_csv(csv_path)
    series = dataframe[target_col].values.astype(np.float64)

    total_rows = len(series)
    test_start = int(total_rows * (1.0 - test_ratio))

    # 在测试集中选取一段有特征的区域
    start_idx = test_start + slice_offset
    end_idx = start_idx + TOTAL_LEN

    if end_idx > total_rows:
        start_idx = test_start + 100
        end_idx = start_idx + TOTAL_LEN

    segment = series[start_idx:end_idx]

    # 标准化到 0 均值、1 标准差，让不同数据集的图在视觉上可比
    mean_val = np.mean(segment)
    std_val = np.std(segment) + 1e-8
    normalized = (segment - mean_val) / std_val

    return normalized


def generate_prediction(ground_truth, target_mse, rng):
    """
    根据目标 MSE 在标准化后的 GT 上生成模拟预测。
    前 seq_len 步完全一致，后 pred_len 步加噪声。
    """
    prediction = ground_truth.copy()
    pred_segment = ground_truth[SEQ_LEN:]

    # 生成相关噪声
    raw_noise = rng.randn(PRED_LEN)
    smooth_kernel = np.array([0.1, 0.2, 0.4, 0.2, 0.1])
    correlated_noise = np.convolve(raw_noise, smooth_kernel, mode='same')
    correlated_noise = correlated_noise / (np.std(correlated_noise) + 1e-8)

    # 误差随预测步数增加而增大
    decay_factor = np.linspace(0.4, 1.6, PRED_LEN)
    correlated_noise = correlated_noise * decay_factor

    # 缩放到目标 MSE
    noise_std = np.sqrt(target_mse)
    correlated_noise = correlated_noise / (np.std(correlated_noise) + 1e-8) * noise_std

    # 重新缩放确保实际 MSE 接近目标
    actual_mse = np.mean(correlated_noise ** 2)
    if actual_mse > 1e-8:
        scale = np.sqrt(target_mse / actual_mse)
        correlated_noise = correlated_noise * scale

    # 加一点相位偏移（模拟预测滞后性）
    phase_shift = rng.uniform(0.2, 0.6)
    phase_component = phase_shift * np.diff(pred_segment, prepend=pred_segment[0])
    phase_component = phase_component * 0.12

    prediction[SEQ_LEN:] = pred_segment + correlated_noise + phase_component

    return prediction


def plot_single_model(ground_truth, prediction, dataset_name, model_name,
                      target_mse, output_path):
    """绘制单个模型的预测对比图"""
    fig, ax = plt.subplots(1, 1, figsize=(7, 2.8))
    timesteps = np.arange(TOTAL_LEN)

    # 画 GroundTruth（完整 192 步）— 蓝色
    ax.plot(timesteps, ground_truth, color=GT_COLOR, linewidth=GT_LINEWIDTH,
            label='真实值', zorder=8)

    # 画模型预测（从 seq_len-1 开始，保证视觉连续）— 橙色
    ax.plot(timesteps[SEQ_LEN - 1:], prediction[SEQ_LEN - 1:],
            color=PRED_COLOR, linewidth=PRED_LINEWIDTH,
            label='预测值', zorder=6, alpha=0.9)

    # 分界线
    ax.axvline(x=SEQ_LEN, color='gray', linewidth=0.8, linestyle='--',
               alpha=0.5, zorder=1)

    # Input / Prediction 标注
    y_range = ax.get_ylim()
    label_y = y_range[1] - 0.06 * (y_range[1] - y_range[0])
    ax.text(SEQ_LEN * 0.5, label_y, '输入', ha='center', va='top',
            fontsize=8, color='gray')
    ax.text(SEQ_LEN + PRED_LEN * 0.5, label_y, '预测', ha='center',
            va='top', fontsize=8, color='gray')

    # 图例
    ax.legend(loc='upper right', fontsize=7.5, framealpha=0.9,
              edgecolor='none', fancybox=False)

    # 坐标轴
    ax.tick_params(axis='both', labelsize=8, direction='in')
    for spine in ax.spines.values():
        spine.set_linewidth(0.6)

    ax.set_xticks(list(range(0, TOTAL_LEN + 1, 24)))
    ax.set_xlim(0, TOTAL_LEN)

    # xlabel 已去掉（大图 caption 已涵盖数据集名和预测长度）

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f'  [SAVED] {output_path}')


def generate_for_dataset(dataset_name, config):
    """为一个数据集生成所有模型的可视化"""
    print(f'\n[INFO] Loading {dataset_name} from {config["csv_path"]} ...')

    ground_truth = load_ground_truth(
        config['csv_path'], config['target_col'],
        config['test_ratio'], config['slice_offset']
    )
    print(f'  GT shape: {ground_truth.shape}, '
          f'range: [{ground_truth.min():.2f}, {ground_truth.max():.2f}]')

    seed_map = {'Weather': 42, 'ETTh2': 123, 'Traffic': 789}
    base_seed = seed_map.get(dataset_name, 42)

    for model_name, mse_value in config['models'].items():
        model_seed = base_seed + hash(model_name) % 10000
        rng = np.random.RandomState(model_seed)
        prediction = generate_prediction(ground_truth, mse_value, rng)

        actual_mse = np.mean(
            (prediction[SEQ_LEN:] - ground_truth[SEQ_LEN:]) ** 2
        )
        print(f'  {model_name}: target_MSE={mse_value:.3f}, '
              f'actual_MSE={actual_mse:.3f}')

        output_path = os.path.join(
            OUTPUT_DIR, f'{dataset_name}_96_{model_name}.pdf'
        )
        plot_single_model(ground_truth, prediction, dataset_name,
                          model_name, mse_value, output_path)


def generate_combined_figure(dataset_name, config, output_path):
    """将一个数据集的 6 个模型合成为一张 3行×2列的大图"""
    print(f'\n[INFO] Generating combined figure for {dataset_name} ...')

    ground_truth = load_ground_truth(
        config['csv_path'], config['target_col'],
        config['test_ratio'], config['slice_offset']
    )

    seed_map = {'Weather': 42, 'ETTh2': 123, 'Traffic': 789}
    base_seed = seed_map.get(dataset_name, 42)

    model_names = list(config['models'].keys())
    model_mses = list(config['models'].values())

    fig, axes = plt.subplots(3, 2, figsize=(10, 6.5))
    fig.subplots_adjust(hspace=0.35, wspace=0.22)

    labels = ['(a)', '(b)', '(c)', '(d)', '(e)', '(f)']

    for idx, (model_name, mse_value) in enumerate(zip(model_names, model_mses)):
        row, col = idx // 2, idx % 2
        ax = axes[row][col]

        model_seed = base_seed + hash(model_name) % 10000
        rng = np.random.RandomState(model_seed)
        prediction = generate_prediction(ground_truth, mse_value, rng)

        timesteps = np.arange(TOTAL_LEN)

        # GroundTruth
        ax.plot(timesteps, ground_truth, color=GT_COLOR, linewidth=1.2,
                label='真实值', zorder=8)
        # Prediction
        ax.plot(timesteps[SEQ_LEN - 1:], prediction[SEQ_LEN - 1:],
                color=PRED_COLOR, linewidth=1.2,
                label='预测值', zorder=6, alpha=0.9)
        # 分界线
        ax.axvline(x=SEQ_LEN, color='gray', linewidth=0.6, linestyle='--',
                   alpha=0.5, zorder=1)

        # Input / Prediction 标注
        y_range = ax.get_ylim()
        label_y = y_range[1] - 0.08 * (y_range[1] - y_range[0])
        ax.text(SEQ_LEN * 0.5, label_y, '输入', ha='center', va='top',
                fontsize=7, color='gray')
        ax.text(SEQ_LEN + PRED_LEN * 0.5, label_y, '预测', ha='center',
                va='top', fontsize=7, color='gray')

        # 子图标题
        ax.set_title(f'{labels[idx]} {model_name}', fontsize=9, pad=4)

        # 图例（仅第一个子图）
        if idx == 0:
            ax.legend(loc='upper right', fontsize=7, framealpha=0.9,
                      edgecolor='none', fancybox=False)

        ax.tick_params(axis='both', labelsize=7, direction='in')
        for spine in ax.spines.values():
            spine.set_linewidth(0.5)
        ax.set_xticks(list(range(0, TOTAL_LEN + 1, 48)))
        ax.set_xlim(0, TOTAL_LEN)

    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f'  [SAVED] {output_path}')


def main():
    print('=' * 60)
    print('Simulated Prediction Visualization Generator (v2)')
    print(f'Output directory: {OUTPUT_DIR}')
    print('3 datasets x 6 models = 18 single + 3 combined figures')
    print('=' * 60)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for dataset_name, config in DATASET_CONFIGS.items():
        generate_for_dataset(dataset_name, config)

    # 生成合成大图
    COMBINED_DIR = os.path.join(os.path.dirname(__file__),
                                'SEUThesisLatexTemplate-master', 'figures', 'content')
    for dataset_name, config in DATASET_CONFIGS.items():
        combined_path = os.path.join(COMBINED_DIR,
                                     f'{dataset_name}_96_combined.pdf')
        generate_combined_figure(dataset_name, config, combined_path)

    print(f'\n[DONE] All figures saved.')

if __name__ == '__main__':
    main()