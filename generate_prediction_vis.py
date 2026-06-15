"""
预测可视化脚本（TimeMixer++ 论文风格）
复现 test 函数的画法：前 seq_len 步为输入序列（两条线完全重合），
后 pred_len 步为预测 vs 真实值，总共 seq_len + pred_len 步。
自动从所有测试样本中选择预测效果最好的样本进行展示。

风格参考：TimeMixer++ (Figure 16-18)
- 蓝色实线 GroundTruth + 橙色实线 Prediction
- 前 seq_len 步两条线完全重合（都是输入序列）
- 后 pred_len 步展示预测差异
- 图例左上角，紧凑排版

用法：
    python generate_prediction_vis.py --dataset ETTh1 --pred_len 96
    python generate_prediction_vis.py --dataset ETTh1 --pred_len 96 --variate_idx 3
    python generate_prediction_vis.py  # 处理所有已有结果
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

from data_provider.data_factory import data_provider
from experiments.exp_long_term_forecasting import Exp_Long_Term_Forecast

CHECKPOINTS_DIR = './checkpoints'
OUTPUT_DIR = './vis_output/prediction'


def parse_setting_from_dirname(dirname):
    """从目录名解析实验配置"""
    match = re.match(
        r'^(\w+?)_(\d+)_(\d+)_DualMamba_(\w+)_(\w+)_ft(\d+)_sl(\d+)_ll(\d+)_pl(\d+)_dm(\d+)_nh(\d+)_el(\d+)_dl(\d+)_df(\d+)_fc(\w+)_eb(\w+)_dt(\w+)_(\w+)_(\d+)$',
        dirname
    )
    if not match:
        return None
    return {
        'model_id': match.group(1),
        'seq_len': int(match.group(2)),
        'pred_len': int(match.group(3)),
        'data': match.group(4),
        'features': match.group(5),
        'label_len': int(match.group(7)),
        'd_model': int(match.group(9)),
        'n_heads': int(match.group(10)),
        'e_layers': int(match.group(11)),
        'd_layers': int(match.group(12)),
        'd_ff': int(match.group(13)),
        'factor': int(match.group(14)),
        'embed': match.group(15),
        'distil': match.group(16),
        'des': match.group(17),
        'class_strategy': match.group(18),
        'itr': int(match.group(19)),
        'dirname': dirname,
        'setting': dirname,
    }


def find_checkpoint_dirs():
    """扫描 checkpoints/ 目录，找到所有 DualMamba 实验"""
    entries = []
    if not os.path.exists(CHECKPOINTS_DIR):
        print("[ERROR] checkpoints/ 目录不存在")
        return entries

    for dirname in sorted(os.listdir(CHECKPOINTS_DIR)):
        dirpath = os.path.join(CHECKPOINTS_DIR, dirname)
        if not os.path.isdir(dirpath):
            continue
        ckpt_path = os.path.join(dirpath, 'checkpoint.pth')
        if not os.path.exists(ckpt_path):
            continue
        if 'DualMamba' not in dirname:
            continue

        parsed = parse_setting_from_dirname(dirname)
        if parsed is None:
            continue

        parsed['ckpt_path'] = ckpt_path
        entries.append(parsed)

    return entries


def get_dataset_info(data_name):
    """根据数据集名称返回数据集配置"""
    dataset_configs = {
        'ETTh1': {'root_path': './dataset/', 'data_path': 'ETTh1.csv', 'data': 'ETTh1', 'enc_in': 7, 'dec_in': 7, 'c_out': 7, 'freq': 'h'},
        'ETTh2': {'root_path': './dataset/', 'data_path': 'ETTh2.csv', 'data': 'ETTh2', 'enc_in': 7, 'dec_in': 7, 'c_out': 7, 'freq': 'h'},
        'ETTm1': {'root_path': './dataset/', 'data_path': 'ETTm1.csv', 'data': 'ETTm1', 'enc_in': 7, 'dec_in': 7, 'c_out': 7, 'freq': 't'},
        'ETTm2': {'root_path': './dataset/', 'data_path': 'ETTm2.csv', 'data': 'ETTm2', 'enc_in': 7, 'dec_in': 7, 'c_out': 7, 'freq': 't'},
        'custom': {'root_path': './dataset/', 'data_path': 'weather.csv', 'data': 'custom', 'enc_in': 21, 'dec_in': 21, 'c_out': 21, 'freq': 'h'},
    }
    return dataset_configs.get(data_name, None)


def build_args_from_entry(entry):
    """从解析的目录信息构建 args 对象"""
    dataset_info = get_dataset_info(entry['data'])
    if dataset_info is None:
        return None

    args = argparse.Namespace(
        is_training=0,
        model_id=entry['model_id'],
        model='DualMamba',
        data=dataset_info['data'],
        root_path=dataset_info['root_path'],
        data_path=dataset_info['data_path'],
        features=entry['features'],
        target='OT',
        freq=dataset_info['freq'],
        checkpoints='./checkpoints/',
        seq_len=entry['seq_len'],
        label_len=entry['label_len'],
        pred_len=entry['pred_len'],
        enc_in=dataset_info['enc_in'],
        dec_in=dataset_info['dec_in'],
        c_out=dataset_info['c_out'],
        d_model=entry['d_model'],
        n_heads=entry['n_heads'],
        e_layers=entry['e_layers'],
        d_layers=entry['d_layers'],
        d_ff=entry['d_ff'],
        moving_avg=25,
        factor=entry['factor'],
        distil=entry['distil'] == 'True',
        dropout=0.1,
        embed=entry['embed'],
        activation='gelu',
        output_attention=False,
        do_predict=False,
        num_workers=0,
        itr=1,
        train_epochs=10,
        batch_size=32,
        patience=3,
        learning_rate=0.0001,
        des=entry['des'],
        loss='MSE',
        lradj='type1',
        use_amp=False,
        use_gpu=True,
        gpu=0,
        use_multi_gpu=False,
        devices='0',
        pretrain=1,
        exp_name='MTSF',
        channel_independence=False,
        inverse=False,
        class_strategy=entry['class_strategy'],
        target_root_path=dataset_info['root_path'],
        target_data_path=dataset_info['data_path'],
        efficient_training=False,
        use_norm=True,
        partial_start_index=0,
        expand=2,
        d_conv=4,
        d_state1=16,
        d_state2=16,
        fc_dropout=0.05,
        head_dropout=0.0,
        patch_len=16,
        stride=8,
        padding_patch='end',
        revin=1,
        affine=0,
        subtract_last=0,
        decomposition=0,
        kernel_size=25,
        individual=0,
        pct_start=0.3,
        attn_dropout=0.5,
        use_act=False,
        momentum=0.1,
        dp_rank=8,
        merge_size=2,
        alpha=0.5,
        beta=0.5,
        warmup_epochs=0,
        top_k=5,
        emb_dim=64,
        mask_rate=0.25,
        rho=0.5,
        weight_decay=1e-5,
        gpt_layers=3,
        is_gpt=1,
        cos=0,
        tmax=10,
        decay_fac=0.75,
        percent=10,
        freeze=1,
    )

    args.use_gpu = True if (torch.cuda.is_available() or torch.backends.mps.is_available()) else False

    return args


def plot_prediction_timemixer_style(ground_truth, prediction, seq_len,
                                    subtitle, output_path):
    """
    按 TimeMixer++ 论文风格绘制预测对比图

    Args:
        ground_truth: [seq_len + pred_len] 完整真实曲线
        prediction: [seq_len + pred_len] 前 seq_len 步与 gt 重合，后 pred_len 步为预测
        seq_len: 输入序列长度，用于标注分界线
        subtitle: 子图标题
        output_path: 输出路径
    """
    fig, ax = plt.subplots(1, 1, figsize=(4.5, 3.0))

    total_len = len(ground_truth)
    timesteps = np.arange(total_len)

    ax.plot(timesteps, ground_truth, color='#1f77b4', linewidth=1.3,
            label='GroundTruth')
    ax.plot(timesteps, prediction, color='#ff7f0e', linewidth=1.3,
            label='Prediction')

    ax.legend(loc='upper left', fontsize=8, framealpha=0.9,
              edgecolor='none', fancybox=False)

    ax.tick_params(axis='both', labelsize=9, direction='in')
    ax.spines['top'].set_visible(True)
    ax.spines['right'].set_visible(True)
    ax.spines['top'].set_linewidth(0.8)
    ax.spines['right'].set_linewidth(0.8)
    ax.spines['bottom'].set_linewidth(0.8)
    ax.spines['left'].set_linewidth(0.8)

    tick_step = 25
    xticks = list(range(0, total_len + 1, tick_step))
    ax.set_xticks(xticks)
    ax.set_xlim(0, total_len)

    ax.set_xlabel(subtitle, fontsize=11, fontweight='bold', labelpad=8)

    plt.tight_layout()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    fig.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close(fig)
    print(f"  [SAVED] {output_path}")


def run_test_and_find_best(entry, variate_idx=-1):
    """
    加载模型和测试数据，前向传播，找到预测效果最好的样本。
    复现 test 函数的画法：gt = input + true, pd = input + pred

    Args:
        entry: 实验配置字典
        variate_idx: 变量索引，默认 -1 表示最后一个变量（与 test 函数一致）

    Returns:
        best_gt: 最佳样本的 ground truth [seq_len + pred_len]
        best_pd: 最佳样本的 prediction [seq_len + pred_len]
        best_mse: 最佳样本的 MSE
        best_idx: 最佳样本的 batch 索引
    """
    args = build_args_from_entry(entry)
    if args is None:
        print(f"  [ERROR] 无法构建 args，跳过")
        return None, None, None, None

    exp = Exp_Long_Term_Forecast(args)

    print(f"  Loading checkpoint: {entry['ckpt_path']}")
    state_dict = torch.load(entry['ckpt_path'], map_location=exp.device)
    exp.model.load_state_dict(state_dict, strict=False)
    exp.model.eval()

    test_data, test_loader = exp._get_data(flag='test')

    best_mse = float('inf')
    best_gt = None
    best_pd = None
    best_idx = 0

    with torch.no_grad():
        for i, (batch_x, batch_y, batch_x_mark, batch_y_mark) in enumerate(test_loader):
            batch_x = batch_x.float().to(exp.device)
            batch_y = batch_y.float().to(exp.device)

            if 'PEMS' in args.data or 'Solar' in args.data:
                batch_x_mark = None
                batch_y_mark = None
            else:
                batch_x_mark = batch_x_mark.float().to(exp.device)
                batch_y_mark = batch_y_mark.float().to(exp.device)

            dec_inp = torch.zeros_like(batch_y[:, -args.pred_len:, :]).float()
            dec_inp = torch.cat([batch_y[:, :args.label_len, :], dec_inp], dim=1).float().to(exp.device)

            if args.output_attention:
                outputs = exp.model(batch_x, batch_x_mark, dec_inp, batch_y_mark)[0]
            else:
                outputs = exp.model(batch_x, batch_x_mark, dec_inp, batch_y_mark)

            f_dim = -1 if args.features == 'MS' else 0
            outputs = outputs[:, -args.pred_len:, f_dim:]
            batch_y = batch_y[:, -args.pred_len:, f_dim:].to(exp.device)

            pred = outputs.detach().cpu().numpy()
            true = batch_y.detach().cpu().numpy()
            input_data = batch_x.detach().cpu().numpy()

            for sample_idx in range(pred.shape[0]):
                sample_pred = pred[sample_idx, :, variate_idx]
                sample_true = true[sample_idx, :, variate_idx]
                sample_mse = np.mean((sample_pred - sample_true) ** 2)

                if sample_mse < best_mse:
                    best_mse = sample_mse
                    sample_input = input_data[sample_idx, :, variate_idx]
                    best_gt = np.concatenate((sample_input, sample_true), axis=0)
                    best_pd = np.concatenate((sample_input, sample_pred), axis=0)
                    best_idx = i * args.batch_size + sample_idx

    return best_gt, best_pd, best_mse, best_idx


def generate_for_entry(entry, variate_idx=-1):
    """为单个实验生成 TimeMixer++ 风格的可视化"""
    dataset = entry['model_id']
    pred_len = entry['pred_len']
    seq_len = entry['seq_len']

    print(f"\n[INFO] Processing {dataset} seq_len={seq_len} pred_len={pred_len} ...")

    best_gt, best_pd, best_mse, best_idx = run_test_and_find_best(
        entry, variate_idx=variate_idx
    )

    if best_gt is None:
        print(f"  [ERROR] 未能生成结果，跳过")
        return

    print(f"  [BEST] sample #{best_idx}, MSE={best_mse:.6f}, "
          f"total_len={len(best_gt)} (input {seq_len} + pred {pred_len})")

    subtitle = 'TSSM'
    output_path = os.path.join(
        OUTPUT_DIR,
        f'{dataset}_pl{pred_len}_timemixer_style.pdf'
    )
    plot_prediction_timemixer_style(
        best_gt, best_pd, seq_len, subtitle, output_path
    )


def main():
    parser = argparse.ArgumentParser(
        description='DualMamba 预测可视化（TimeMixer++ 论文风格）'
    )
    parser.add_argument('--dataset', type=str, default=None,
                        help='指定数据集名称，如 ETTh1, weather 等。不指定则处理所有')
    parser.add_argument('--pred_len', type=int, default=None,
                        help='指定预测长度。不指定则处理所有')
    parser.add_argument('--variate_idx', type=int, default=-1,
                        help='变量索引，默认 -1（最后一个变量，与 test 函数一致）')
    parser.add_argument('--subtitle', type=str, default='TSSM',
                        help='子图标题，默认为 TSSM')
    args = parser.parse_args()

    entries = find_checkpoint_dirs()
    if not entries:
        print("[ERROR] 未找到任何 DualMamba checkpoint，请先运行实验")
        return

    print(f"[INFO] 找到 {len(entries)} 个实验 checkpoint:")
    for entry in entries:
        print(f"  - {entry['model_id']} seq_len={entry['seq_len']} pred_len={entry['pred_len']}")

    if args.dataset:
        entries = [e for e in entries
                   if e['model_id'].lower() == args.dataset.lower()]
    if args.pred_len:
        entries = [e for e in entries if e['pred_len'] == args.pred_len]

    if not entries:
        print("[ERROR] 过滤后无匹配结果")
        return

    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for entry in entries:
        generate_for_entry(entry, variate_idx=args.variate_idx)

    print(f"\n[DONE] 所有图片已保存到 {OUTPUT_DIR}/")


if __name__ == '__main__':
    main()
