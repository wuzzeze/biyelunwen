"""
频谱相似度热力图生成脚本
加载训练好的 DualMamba checkpoint，前向传播提取 SSE 的频谱相似度矩阵并可视化
支持 Mac MPS 加速

用法：
    python generate_spectral_heatmap.py --dataset ETTh1 --pred_len 96
    python generate_spectral_heatmap.py --dataset weather --pred_len 96 --num_samples 5
"""

# ========== macOS 兼容层初始化（必须在其他导入之前）==========
from compat import setup_mamba_compat
setup_mamba_compat()
# ========== 兼容层初始化结束 ==========

import os
os.environ['PYTORCH_MPS_HIGH_WATERMARK_RATIO'] = '0.0'

import re
import argparse
import numpy as np
import torch
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'Times New Roman'
plt.rcParams['font.size'] = 12
plt.rcParams['axes.linewidth'] = 1.2

CHECKPOINTS_DIR = './checkpoints'
OUTPUT_DIR = './vis_output/spectral_heatmap'

# 数据集配置：数据集名 -> (data 参数, root_path, data_path, enc_in)
DATASET_CONFIG = {
    'ETTh1': ('ETTh1', './dataset/', 'ETTh1.csv', 7),
    'ETTh2': ('ETTh2', './dataset/', 'ETTh2.csv', 7),
    'ETTm1': ('ETTm1', './dataset/', 'ETTm1.csv', 7),
    'ETTm2': ('ETTm2', './dataset/', 'ETTm2.csv', 7),
    'weather': ('custom', './dataset/', 'weather.csv', 21),
    'ECL': ('custom', './dataset/', 'electricity.csv', 321),
    'traffic': ('custom', './dataset/', 'traffic.csv', 862),
}

# ETT 数据集的变量名
ETT_VARIABLE_NAMES = ['HUFL', 'HULL', 'MUFL', 'MULL', 'LUFL', 'LULL', 'OT']


def find_checkpoint_dir(dataset, pred_len):
    """根据数据集和预测长度查找对应的 checkpoint 目录"""
    if not os.path.exists(CHECKPOINTS_DIR):
        return None

    for dirname in sorted(os.listdir(CHECKPOINTS_DIR)):
        match = re.match(r'^(\w+?)_(\d+)_(\d+)_DualMamba_', dirname)
        if match:
            dir_dataset = match.group(1)
            dir_pred_len = int(match.group(3))
            if dir_dataset.lower() == dataset.lower() and dir_pred_len == pred_len:
                checkpoint_path = os.path.join(CHECKPOINTS_DIR, dirname, 'checkpoint.pth')
                if os.path.exists(checkpoint_path):
                    return dirname
    return None


def parse_setting_from_dirname(dirname):
    """从目录名解析模型配置参数"""
    # 格式: {id}_{model}_{data}_{features}_ft{seq_len}_sl{label_len}_ll{pred_len}_pl{d_model}_dm{n_heads}_nh{e_layers}_el{d_layers}_dl{d_ff}_df{factor}_fc{embed}_eb{distil}_dt{des}_{class_strategy}_{itr}
    pattern = (
        r'^(\w+?)_(\d+)_(\d+)_DualMamba_(\w+)_(\w+)_'
        r'ft(\d+)_sl(\d+)_ll(\d+)_'
        r'pl(\d+)_dm(\d+)_nh(\d+)_'
        r'el(\d+)_dl(\d+)_df(\d+)_'
        r'fc(\w+)_eb(\w+)_dt(\w+)_(\w+)_(\d+)$'
    )
    match = re.match(pattern, dirname)
    if not match:
        return None

    groups = match.groups()
    config = {
        'model_id': f'{groups[0]}_{groups[1]}_{groups[2]}',
        'dataset_name': groups[0],
        'seq_len': int(groups[1]),
        'pred_len': int(groups[2]),
        'data': groups[3],
        'features': groups[4],
        'label_len': int(groups[6]),
        'd_model': int(groups[8]),
        'n_heads': int(groups[9]),
        'e_layers': int(groups[10]),
        'd_layers': int(groups[11]),
        'd_ff': int(groups[12]),
        'factor': int(groups[13]),
        'embed': groups[14],
        'distil': groups[15] == 'True',
        'des': groups[16],
        'class_strategy': groups[17],
    }
    return config


def build_args_from_config(config, dataset):
    """根据解析的配置构建 args 对象"""
    data_key, root_path, data_path, enc_in = DATASET_CONFIG[dataset]

    args = argparse.Namespace(
        model='DualMamba',
        data=data_key,
        root_path=root_path,
        data_path=data_path,
        features=config['features'],
        target='OT',
        freq='h',
        seq_len=config['seq_len'],
        label_len=config['label_len'],
        pred_len=config['pred_len'],
        enc_in=enc_in,
        dec_in=enc_in,
        c_out=enc_in,
        d_model=config['d_model'],
        n_heads=config['n_heads'],
        e_layers=config['e_layers'],
        d_layers=config['d_layers'],
        d_ff=config['d_ff'],
        factor=config['factor'],
        embed=config['embed'],
        distil=config['distil'],
        dropout=0.1,
        d_state1=16,
        d_state2=16,
        patch_len=16,
        stride=8,
        use_act=False,
        decomp_kernel=25,
        gumbel_tau=0.5,
        num_workers=0,
        batch_size=1,
        use_gpu=True,
    )
    return args


def load_model_and_data(dataset, pred_len):
    """加载模型 checkpoint 和测试数据"""
    dirname = find_checkpoint_dir(dataset, pred_len)
    if dirname is None:
        raise FileNotFoundError(
            f"未找到 {dataset} pred_len={pred_len} 的 checkpoint"
        )

    config = parse_setting_from_dirname(dirname)
    if config is None:
        raise ValueError(f"无法解析目录名: {dirname}")

    args = build_args_from_config(config, dataset)

    # 选择设备
    if torch.cuda.is_available():
        device = torch.device('cuda')
    elif torch.backends.mps.is_available():
        device = torch.device('mps')
    else:
        device = torch.device('cpu')
    print(f"[INFO] 使用设备: {device}")

    # 构建模型
    from model.DualMamba import Model
    model = Model(args).to(device)

    # 加载 checkpoint
    checkpoint_path = os.path.join(CHECKPOINTS_DIR, dirname, 'checkpoint.pth')
    print(f"[INFO] 加载 checkpoint: {checkpoint_path}")
    state_dict = torch.load(checkpoint_path, map_location=device)
    model.load_state_dict(state_dict)
    model.eval()

    # 加载测试数据
    from data_provider.data_factory import data_provider
    test_data, test_loader = data_provider(args, flag='test')

    return model, test_loader, device, args


def extract_similarity_matrix(model, batch_x, device):
    """
    用于可视化的频谱相似度矩阵

    直接在频谱空间计算余弦相似度（对称矩阵，对角线为 1）。
    不使用 SSE 内部带 self-mask + softmax 的注意力权重输出，
    避免对角线显示为 0 、非对角均均一样的视觉问题。

    Args:
        model: DualMamba 模型（仅用于读取权重；本函数不做前向传播）
        batch_x: 输入数据 [B, L, N]
        device: 计算设备

    Returns:
        similarity_np: 相似度矩阵 [N, N]，对称，对角线为 1
    """
    with torch.no_grad():
        batch_x = batch_x.to(device=device, dtype=torch.float32)

        # RevIN 归一化（与模型 forecast 方法一致）
        means = batch_x.mean(1, keepdim=True).detach()
        batch_x_norm = batch_x - means
        stdev = torch.sqrt(
            torch.var(batch_x_norm, dim=1, keepdim=True, unbiased=False) + 1e-5
        ).detach()
        stdev = torch.clamp(stdev, min=1e-5)
        batch_x_norm = batch_x_norm / stdev
        batch_x_norm = torch.nan_to_num(batch_x_norm, nan=0.0, posinf=0.0, neginf=0.0)

        # [B, N, L]
        x_for_sse = batch_x_norm.permute(0, 2, 1)

        # 1) rFFT 幅度谱（在 CPU 上执行，与 SSE 内部一致）
        x_cpu = x_for_sse.cpu().float()
        x_freq = torch.abs(torch.fft.rfft(x_cpu, dim=-1))  # [B, N, K]
        x_freq = x_freq.to(device)

        # 2) 频谱向量 L2 归一化
        x_freq = x_freq / (x_freq.norm(dim=-1, keepdim=True) + 1e-8)

        # 3) 余弦相似度矩阵（对称，对角线为 1）
        sim = torch.matmul(x_freq, x_freq.transpose(-1, -2))  # [B, N, N]

        # 取第一个 batch 样本
        similarity_np = sim[0].cpu().numpy()

    return similarity_np


def plot_heatmap(similarity, dataset, pred_len, sample_idx, output_path,
                 variable_names=None):
    """
    绘制频谱相似度热力图

    Args:
        similarity: 相似度矩阵 [N, N]
        dataset: 数据集名称
        pred_len: 预测长度
        sample_idx: 样本索引
        output_path: 输出路径
        variable_names: 变量名列表
    """
    num_vars = similarity.shape[0]
    fig_size = max(6, min(num_vars * 0.4, 16))
    fig, ax = plt.subplots(1, 1, figsize=(fig_size + 1, fig_size))

    cmap = plt.cm.YlOrRd
    im = ax.imshow(similarity, cmap=cmap, aspect='equal',
                   vmin=0, vmax=similarity.max())

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label('Spectral Similarity', fontsize=12)

    if variable_names is not None and num_vars <= 30:
        ax.set_xticks(range(num_vars))
        ax.set_yticks(range(num_vars))
        ax.set_xticklabels(variable_names, rotation=45, ha='right', fontsize=9)
        ax.set_yticklabels(variable_names, fontsize=9)
    elif num_vars <= 30:
        ax.set_xticks(range(num_vars))
        ax.set_yticks(range(num_vars))
        ax.set_xticklabels([f'V{i}' for i in range(num_vars)],
                           rotation=45, ha='right', fontsize=9)
        ax.set_yticklabels([f'V{i}' for i in range(num_vars)], fontsize=9)

    ax.set_xlabel('Variable Index', fontsize=13)
    ax.set_ylabel('Variable Index', fontsize=13)
    ax.set_title(
        f'{dataset} — Spectral Similarity Matrix\n'
        f'(Prediction Length = {pred_len}, Sample #{sample_idx})',
        fontsize=14, fontweight='bold'
    )

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"  [SAVED] {output_path}")


def plot_averaged_heatmap(similarity_avg, dataset, pred_len, num_samples,
                          output_path, variable_names=None):
    """绘制多样本平均的频谱相似度热力图"""
    num_vars = similarity_avg.shape[0]
    fig_size = max(6, min(num_vars * 0.4, 16))
    fig, ax = plt.subplots(1, 1, figsize=(fig_size + 1, fig_size))

    cmap = plt.cm.YlOrRd
    im = ax.imshow(similarity_avg, cmap=cmap, aspect='equal',
                   vmin=0, vmax=similarity_avg.max())

    cbar = fig.colorbar(im, ax=ax, fraction=0.046, pad=0.04)
    cbar.set_label('Avg Spectral Similarity', fontsize=12)

    if variable_names is not None and num_vars <= 30:
        ax.set_xticks(range(num_vars))
        ax.set_yticks(range(num_vars))
        ax.set_xticklabels(variable_names, rotation=45, ha='right', fontsize=9)
        ax.set_yticklabels(variable_names, fontsize=9)
    elif num_vars <= 30:
        ax.set_xticks(range(num_vars))
        ax.set_yticks(range(num_vars))
        ax.set_xticklabels([f'V{i}' for i in range(num_vars)],
                           rotation=45, ha='right', fontsize=9)
        ax.set_yticklabels([f'V{i}' for i in range(num_vars)], fontsize=9)

    ax.set_xlabel('Variable Index', fontsize=13)
    ax.set_ylabel('Variable Index', fontsize=13)
    ax.set_title(
        f'{dataset} — Averaged Spectral Similarity Matrix\n'
        f'(Prediction Length = {pred_len}, Averaged over {num_samples} samples)',
        fontsize=14, fontweight='bold'
    )

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"  [SAVED] {output_path}")


def get_variable_names(dataset, num_vars):
    """获取变量名列表"""
    if dataset.startswith('ETT') and num_vars == 7:
        return ETT_VARIABLE_NAMES
    return None


def main():
    parser = argparse.ArgumentParser(description='DualMamba 频谱相似度热力图')
    parser.add_argument('--dataset', type=str, required=True,
                        help='数据集名称: ETTh1, ETTh2, ETTm1, ETTm2, weather, ECL, traffic')
    parser.add_argument('--pred_len', type=int, required=True,
                        help='预测长度: 96, 192, 336, 720')
    parser.add_argument('--num_samples', type=int, default=10,
                        help='用于平均的样本数量，默认 10')
    parser.add_argument('--sample_idx', type=int, default=0,
                        help='单独可视化的样本索引，默认 0')
    args = parser.parse_args()

    dataset = args.dataset
    pred_len = args.pred_len

    if dataset not in DATASET_CONFIG:
        print(f"[ERROR] 不支持的数据集: {dataset}")
        print(f"  支持的数据集: {list(DATASET_CONFIG.keys())}")
        return

    print(f"[INFO] 数据集: {dataset}, 预测长度: {pred_len}")

    # 加载模型和数据
    model, test_loader, device, model_args = load_model_and_data(dataset, pred_len)
    print(f"[INFO] 模型加载成功，变量数: {model_args.enc_in}")

    variable_names = get_variable_names(dataset, model_args.enc_in)

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    # 收集多个样本的相似度矩阵
    all_similarities = []
    num_collected = 0

    for batch_idx, (batch_x, batch_y, batch_x_mark, batch_y_mark) in enumerate(test_loader):
        if num_collected >= args.num_samples:
            break

        similarity = extract_similarity_matrix(model, batch_x, device)
        all_similarities.append(similarity)

        # 为第一个指定样本生成单独的热力图
        if batch_idx == args.sample_idx:
            single_output = os.path.join(
                OUTPUT_DIR,
                f'{dataset}_pl{pred_len}_sample{args.sample_idx}.pdf'
            )
            plot_heatmap(
                similarity, dataset, pred_len, args.sample_idx,
                single_output, variable_names
            )

        num_collected += 1

    if not all_similarities:
        print("[ERROR] 未能提取任何相似度矩阵")
        return

    # 生成平均热力图
    similarity_avg = np.mean(all_similarities, axis=0)
    avg_output = os.path.join(
        OUTPUT_DIR,
        f'{dataset}_pl{pred_len}_averaged_{len(all_similarities)}samples.pdf'
    )
    plot_averaged_heatmap(
        similarity_avg, dataset, pred_len, len(all_similarities),
        avg_output, variable_names
    )

    print(f"\n[DONE] 所有热力图已保存到 {OUTPUT_DIR}/")


if __name__ == '__main__':
    main()
if __name__ == '__main__':
    main()
