"""
FSSM-AD 异常检测任务的训练/推理入口脚本
支持 SMD/MSL/SMAP/SWaT/PSM 数据集

用法:
    训练: python run_anomaly.py --mode train --dataset SMD
    测试: python run_anomaly.py --mode test --dataset SMD
    完整: python run_anomaly.py --mode all --dataset SMD
"""

import argparse
import os
import sys
import time
import numpy as np
import torch
import torch.nn as nn
from torch.utils.data import DataLoader, TensorDataset
from types import SimpleNamespace

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from model.FSSM_AD import Model


# ========== 数据集配置 ==========
DATASET_CONFIGS = {
    'SMD': {
        'n_vars': 38,
        'train_size': 708405,
        'test_size': 708420,
        'anomaly_ratio': 4.2,
        'description': 'Server Machine Dataset (28 machines)',
    },
    'MSL': {
        'n_vars': 55,
        'train_size': 58317,
        'test_size': 73729,
        'anomaly_ratio': 10.5,
        'description': 'Mars Science Laboratory (NASA)',
    },
    'SMAP': {
        'n_vars': 25,
        'train_size': 135183,
        'test_size': 427617,
        'anomaly_ratio': 13.1,
        'description': 'Soil Moisture Active Passive (NASA)',
    },
    'SWaT': {
        'n_vars': 51,
        'train_size': 475200,
        'test_size': 449919,
        'anomaly_ratio': 11.98,
        'description': 'Secure Water Treatment Testbed',
    },
    'PSM': {
        'n_vars': 25,
        'train_size': 87841,
        'test_size': 87841,
        'anomaly_ratio': 27.8,
        'description': 'Pooled Server Metrics (eBay)',
    },
}


def get_model_configs(args, dataset_config):
    """构建模型配置"""
    return SimpleNamespace(
        # 数据配置
        seq_len=args.seq_len,
        enc_in=dataset_config['n_vars'],
        # 模型配置
        d_model=args.d_model,
        patch_size=args.patch_size,
        patch_stride=args.patch_stride,
        e_layers=args.e_layers,
        d_state1=args.d_state,
        d_ff=args.d_ff,
        dropout=args.dropout,
        n_heads=args.n_heads,
        head_dim=args.head_dim,
        n_freqs=args.n_freqs,
        score_lambda=args.score_lambda,
        use_act=False,
    )


def load_real_dataset(dataset_name, data_dir='dataset'):
    """
    加载真实数据集
    支持 SMD/MSL/SMAP/SWaT/PSM

    数据集目录结构（与 Anomaly Transformer 一致）:
        dataset/
        ├── SMD/
        │   ├── SMD_train.npy
        │   ├── SMD_test.npy
        │   └── SMD_test_label.npy
        ├── MSL/
        │   ├── MSL_train.npy
        │   ├── MSL_test.npy
        │   └── MSL_test_label.npy
        ├── SMAP/
        │   ├── SMAP_train.npy
        │   ├── SMAP_test.npy
        │   └── SMAP_test_label.npy
        ├── SWaT/
        │   ├── SWaT_train.npy
        │   ├── SWaT_test.npy
        │   └── SWaT_test_label.npy
        └── PSM/
            ├── train.csv (或 PSM_train.npy)
            ├── test.csv  (或 PSM_test.npy)
            └── test_label.csv (或 PSM_test_label.npy)

    下载地址: https://github.com/thuml/Anomaly-Transformer
    (Google Drive 链接在 README 中)
    """
    ds_dir = os.path.join(data_dir, dataset_name)

    if not os.path.exists(ds_dir):
        raise FileNotFoundError(
            f"数据集目录不存在: {ds_dir}\n"
            f"请从 https://github.com/thuml/Anomaly-Transformer 下载数据集，\n"
            f"解压后放到 {data_dir}/ 目录下。"
        )

    # 尝试加载 npy 格式
    train_npy = os.path.join(ds_dir, f'{dataset_name}_train.npy')
    test_npy = os.path.join(ds_dir, f'{dataset_name}_test.npy')
    label_npy = os.path.join(ds_dir, f'{dataset_name}_test_label.npy')

    if os.path.exists(train_npy):
        train_data = np.load(train_npy)
        test_data = np.load(test_npy)
        test_labels = np.load(label_npy)
    else:
        # 尝试 PSM 格式（csv）
        train_csv = os.path.join(ds_dir, 'train.csv')
        test_csv = os.path.join(ds_dir, 'test.csv')
        label_csv = os.path.join(ds_dir, 'test_label.csv')

        if os.path.exists(train_csv):
            import pandas as pd
            train_data = pd.read_csv(train_csv).values[:, 1:]  # 跳过时间戳列
            test_data = pd.read_csv(test_csv).values[:, 1:]
            test_labels = pd.read_csv(label_csv).values[:, 1:].flatten()
        else:
            raise FileNotFoundError(
                f"在 {ds_dir} 中未找到数据文件。\n"
                f"期望格式: {dataset_name}_train.npy 或 train.csv"
            )

    # 处理 NaN
    train_data = np.nan_to_num(train_data, nan=0.0)
    test_data = np.nan_to_num(test_data, nan=0.0)

    # 标签维度对齐
    if test_labels.ndim == 1:
        pass  # 已经是 [T] 格式
    elif test_labels.ndim == 2:
        test_labels = test_labels.flatten()

    # 训练集标签全为 0（正常）
    train_labels = np.zeros(len(train_data), dtype=int)

    print(f"  Loaded {dataset_name}:")
    print(f"    Train: {train_data.shape}, Test: {test_data.shape}")
    print(f"    Test labels: {test_labels.shape}, anomaly ratio: {test_labels.mean()*100:.2f}%")

    return train_data, train_labels, test_data, test_labels


def generate_synthetic_data(n_samples, n_vars, seq_len, anomaly_ratio=0.05):
    """
    生成合成数据用于测试
    正常数据: 多个正弦波叠加 + 噪声
    异常数据: 在随机位置注入尖峰/漂移
    """
    data = np.zeros((n_samples, n_vars))

    # 生成正常模式
    t = np.arange(n_samples)
    for v in range(n_vars):
        freq1 = np.random.uniform(0.01, 0.1)
        freq2 = np.random.uniform(0.001, 0.01)
        amp1 = np.random.uniform(0.5, 2.0)
        amp2 = np.random.uniform(0.2, 1.0)
        phase1 = np.random.uniform(0, 2 * np.pi)
        phase2 = np.random.uniform(0, 2 * np.pi)
        noise = np.random.normal(0, 0.1, n_samples)
        data[:, v] = (amp1 * np.sin(2 * np.pi * freq1 * t + phase1) +
                       amp2 * np.sin(2 * np.pi * freq2 * t + phase2) + noise)

    # 生成标签
    labels = np.zeros(n_samples, dtype=int)
    n_anomaly = int(n_samples * anomaly_ratio)
    anomaly_starts = np.random.choice(
        n_samples - seq_len, size=max(1, n_anomaly // seq_len), replace=False
    )

    for start in anomaly_starts:
        length = np.random.randint(seq_len // 4, seq_len)
        end = min(start + length, n_samples)
        labels[start:end] = 1

        # 注入异常
        anomaly_type = np.random.choice(['spike', 'drift', 'noise'])
        affected_vars = np.random.choice(
            n_vars, size=np.random.randint(1, max(2, n_vars // 3)), replace=False
        )
        if anomaly_type == 'spike':
            data[start:end, affected_vars] += np.random.uniform(3, 8, size=(end - start, len(affected_vars)))
        elif anomaly_type == 'drift':
            drift = np.linspace(0, np.random.uniform(2, 5), end - start)
            data[start:end, affected_vars] += drift[:, None]
        else:
            data[start:end, affected_vars] += np.random.normal(0, 2, size=(end - start, len(affected_vars)))

    return data, labels


def create_windows(data, labels, seq_len, step=1):
    """将时间序列切分为滑动窗口"""
    windows = []
    window_labels = []
    for i in range(0, len(data) - seq_len + 1, step):
        windows.append(data[i:i + seq_len])
        window_labels.append(labels[i:i + seq_len])
    return np.array(windows), np.array(window_labels)


def train(model, train_loader, optimizer, criterion, device, epoch):
    """训练一个 epoch"""
    model.train()
    total_loss = 0
    n_batches = 0

    for batch_x, _ in train_loader:
        batch_x = batch_x.float().to(device)
        optimizer.zero_grad()

        # 前向传播
        x_recon, energy = model(batch_x)

        # 重构损失
        loss = criterion(x_recon, batch_x)

        loss.backward()
        torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
        optimizer.step()

        total_loss += loss.item()
        n_batches += 1

    avg_loss = total_loss / n_batches
    print(f"  Epoch {epoch}: loss = {avg_loss:.6f}")
    return avg_loss


def evaluate(model, test_loader, device):
    """评估模型，计算异常分数"""
    model.eval()
    all_scores = []
    all_labels = []

    with torch.no_grad():
        for batch_x, batch_y in test_loader:
            batch_x = batch_x.float().to(device)

            # 前向传播
            x_recon, energy = model(batch_x)

            # 计算异常分数
            scores = model.compute_anomaly_score(batch_x, x_recon, energy)
            all_scores.append(scores.cpu().numpy())
            all_labels.append(batch_y.numpy())

    all_scores = np.concatenate(all_scores, axis=0)
    all_labels = np.concatenate(all_labels, axis=0)

    return all_scores, all_labels


def point_adjust_f1(scores, labels, anomaly_ratio):
    """
    Point-Adjust F1 评估
    如果一个连续异常段中有任意一个点被检测到，则该段内所有点都被视为正确检测
    """
    # 使用百分位数作为阈值
    threshold = np.percentile(scores.flatten(), 100 - anomaly_ratio)
    preds = (scores.flatten() > threshold).astype(int)
    labels_flat = labels.flatten()

    # Point-Adjust
    anomaly_segments = []
    in_segment = False
    start = 0
    for i in range(len(labels_flat)):
        if labels_flat[i] == 1 and not in_segment:
            start = i
            in_segment = True
        elif labels_flat[i] == 0 and in_segment:
            anomaly_segments.append((start, i))
            in_segment = False
    if in_segment:
        anomaly_segments.append((start, len(labels_flat)))

    # 如果异常段中有任意一个点被检测到，则整段都算正确
    adjusted_preds = preds.copy()
    for start, end in anomaly_segments:
        if np.any(preds[start:end] == 1):
            adjusted_preds[start:end] = 1

    # 计算 P/R/F1
    tp = np.sum((adjusted_preds == 1) & (labels_flat == 1))
    fp = np.sum((adjusted_preds == 1) & (labels_flat == 0))
    fn = np.sum((adjusted_preds == 0) & (labels_flat == 1))

    precision = tp / (tp + fp + 1e-8)
    recall = tp / (tp + fn + 1e-8)
    f1 = 2 * precision * recall / (precision + recall + 1e-8)

    return precision, recall, f1


def main():
    parser = argparse.ArgumentParser(description='FSSM-AD Anomaly Detection')
    # 运行模式
    parser.add_argument('--mode', type=str, default='all', choices=['train', 'test', 'all'])
    parser.add_argument('--dataset', type=str, default='SMD', choices=list(DATASET_CONFIGS.keys()))

    # 模型超参数
    parser.add_argument('--seq_len', type=int, default=192)
    parser.add_argument('--d_model', type=int, default=128)
    parser.add_argument('--patch_size', type=int, default=16)
    parser.add_argument('--patch_stride', type=int, default=8)
    parser.add_argument('--e_layers', type=int, default=3)
    parser.add_argument('--d_state', type=int, default=16)
    parser.add_argument('--d_ff', type=int, default=128)
    parser.add_argument('--dropout', type=float, default=0.2)
    parser.add_argument('--n_heads', type=int, default=2)
    parser.add_argument('--head_dim', type=int, default=64)
    parser.add_argument('--n_freqs', type=int, default=16)
    parser.add_argument('--score_lambda', type=float, default=0.2)

    # 训练超参数
    parser.add_argument('--epochs', type=int, default=3)
    parser.add_argument('--batch_size', type=int, default=32)
    parser.add_argument('--lr', type=float, default=1e-4)
    parser.add_argument('--use_synthetic', action='store_true', default=False,
                        help='使用合成数据（无真实数据集时开启）')
    parser.add_argument('--data_dir', type=str, default='dataset',
                        help='真实数据集根目录')

    # 其他
    parser.add_argument('--save_dir', type=str, default='checkpoints/fssm_ad')
    parser.add_argument('--device', type=str, default='auto')

    args = parser.parse_args()

    # 设备选择
    if args.device == 'auto':
        if torch.cuda.is_available():
            device = torch.device('cuda')
        elif hasattr(torch.backends, 'mps') and torch.backends.mps.is_available():
            device = torch.device('cpu')  # MPS 不支持 FFT，使用 CPU
        else:
            device = torch.device('cpu')
    else:
        device = torch.device(args.device)

    print(f"Device: {device}")

    # 数据集配置
    dataset_config = DATASET_CONFIGS[args.dataset]
    print(f"\nDataset: {args.dataset} - {dataset_config['description']}")
    print(f"  Variables: {dataset_config['n_vars']}")
    print(f"  Anomaly ratio: {dataset_config['anomaly_ratio']}%")

    # ========== 数据加载 ==========
    n_vars = dataset_config['n_vars']

    if args.use_synthetic:
        # 合成数据模式
        print("\nGenerating synthetic data...")
        train_data, train_labels = generate_synthetic_data(
            n_samples=min(5000, dataset_config['train_size']),
            n_vars=n_vars,
            seq_len=args.seq_len,
            anomaly_ratio=0.0,  # 训练集无异常
        )
        test_data, test_labels = generate_synthetic_data(
            n_samples=min(5000, dataset_config['test_size']),
            n_vars=n_vars,
            seq_len=args.seq_len,
            anomaly_ratio=dataset_config['anomaly_ratio'] / 100,
        )
    else:
        # 真实数据集模式
        print(f"\nLoading real dataset from {args.data_dir}/...")
        train_data, train_labels, test_data, test_labels = load_real_dataset(
            args.dataset, data_dir=args.data_dir
        )
        # 真实数据集的变量数可能与配置不同，以实际数据为准
        actual_n_vars = train_data.shape[1]
        if actual_n_vars != n_vars:
            print(f"  [WARN] 配置变量数 {n_vars} != 实际变量数 {actual_n_vars}，以实际为准")
            n_vars = actual_n_vars
            dataset_config['n_vars'] = actual_n_vars

    # 数据标准化（仅对真实数据集，合成数据已经是标准化的）
    if not args.use_synthetic:
        train_mean = train_data.mean(axis=0, keepdims=True)
        train_std = train_data.std(axis=0, keepdims=True) + 1e-8
        train_data = (train_data - train_mean) / train_std
        test_data = (test_data - train_mean) / train_std

    # 创建滑动窗口
    step = args.seq_len // 2
    train_windows, train_wlabels = create_windows(train_data, train_labels, args.seq_len, step=step)
    test_windows, test_wlabels = create_windows(test_data, test_labels, args.seq_len, step=1)

    # 限制数据集大小（避免 CPU 上训练过慢）
    max_train = min(len(train_windows), 5000)
    max_test = min(len(test_windows), 2000)
    if len(train_windows) > max_train:
        indices = np.random.choice(len(train_windows), max_train, replace=False)
        train_windows = train_windows[indices]
        train_wlabels = train_wlabels[indices]
        print(f"  [INFO] 训练集采样至 {max_train} 个窗口")
    test_windows = test_windows[:max_test]
    test_wlabels = test_wlabels[:max_test]

    print(f"  Train windows: {train_windows.shape}")
    print(f"  Test windows: {test_windows.shape}")

    # DataLoader
    train_dataset = TensorDataset(
        torch.FloatTensor(train_windows),
        torch.LongTensor(train_wlabels),
    )
    test_dataset = TensorDataset(
        torch.FloatTensor(test_windows),
        torch.LongTensor(test_wlabels),
    )
    train_loader = DataLoader(train_dataset, batch_size=args.batch_size, shuffle=True)
    test_loader = DataLoader(test_dataset, batch_size=args.batch_size, shuffle=False)

    # 构建模型
    model_configs = get_model_configs(args, dataset_config)
    model = Model(model_configs).to(device)
    params = sum(p.numel() for p in model.parameters())
    print(f"\nModel parameters: {params:,}")

    # 优化器和损失
    optimizer = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-5)
    criterion = nn.MSELoss()

    # 保存目录
    os.makedirs(args.save_dir, exist_ok=True)
    ckpt_path = os.path.join(args.save_dir, f'{args.dataset}_best.pth')

    # ========== 训练 ==========
    if args.mode in ['train', 'all']:
        print(f"\n{'='*50}")
        print(f"Training on {args.dataset} for {args.epochs} epochs...")
        print(f"{'='*50}")

        best_loss = float('inf')
        for epoch in range(1, args.epochs + 1):
            t0 = time.time()
            loss = train(model, train_loader, optimizer, criterion, device, epoch)
            elapsed = time.time() - t0
            print(f"    Time: {elapsed:.1f}s")

            if loss < best_loss:
                best_loss = loss
                torch.save(model.state_dict(), ckpt_path)
                print(f"    Saved best model (loss={best_loss:.6f})")

    # ========== 测试 ==========
    if args.mode in ['test', 'all']:
        print(f"\n{'='*50}")
        print(f"Evaluating on {args.dataset}...")
        print(f"{'='*50}")

        if os.path.exists(ckpt_path):
            model.load_state_dict(torch.load(ckpt_path, map_location=device))
            print(f"  Loaded checkpoint: {ckpt_path}")

        scores, labels = evaluate(model, test_loader, device)
        precision, recall, f1 = point_adjust_f1(
            scores, labels, dataset_config['anomaly_ratio']
        )

        print(f"\n  Results on {args.dataset}:")
        print(f"    Precision: {precision:.4f}")
        print(f"    Recall:    {recall:.4f}")
        print(f"    F1-score:  {f1:.4f}")

    print("\nDone!")


if __name__ == '__main__':
    main()
