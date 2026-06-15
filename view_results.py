"""
一键查看所有实验结果
用法: python view_results.py
"""
import os
import numpy as np

results_dir = "results"

print("=" * 80)
print(f"{'数据集':<12} {'预测长度':<10} {'MSE':<12} {'MAE':<12} {'RMSE':<12}")
print("=" * 80)

# 收集所有结果并按数据集和预测长度排序
all_results = []

for folder in sorted(os.listdir(results_dir)):
    metrics_path = os.path.join(results_dir, folder, "metrics.npy")
    if not os.path.exists(metrics_path):
        continue

    metrics = np.load(metrics_path, allow_pickle=True)

    # 从文件夹名解析数据集和预测长度
    # 格式: ETTh2_96_96_DualMamba_...  或  weather_96_96_DualMamba_...
    parts = folder.split("_")
    dataset = parts[0]
    # 处理 ETTh1/ETTh2/ETTm1/ETTm2 这种两段式名称
    if dataset in ["ETTh1", "ETTh2", "ETTm1", "ETTm2"]:
        pred_len = parts[2]
    elif dataset == "weather":
        pred_len = parts[2]
    elif dataset == "ECL":
        pred_len = parts[2]
    elif dataset == "Traffic":
        pred_len = parts[2]
    else:
        pred_len = parts[2]

    # metrics 格式: np.array([mae, mse, rmse, mape, mspe])
    mae = float(metrics[0])
    mse = float(metrics[1])
    rmse = float(metrics[2])

    all_results.append((dataset, int(pred_len), mse, mae, rmse))

# 按数据集名和预测长度排序
all_results.sort(key=lambda x: (x[0], x[1]))

current_dataset = ""
for dataset, pred_len, mse, mae, rmse in all_results:
    if dataset != current_dataset:
        if current_dataset:
            print("-" * 80)
        current_dataset = dataset
    print(f"{dataset:<12} {pred_len:<10} {mse:<12.4f} {mae:<12.4f} {rmse:<12.4f}")

print("=" * 80)
