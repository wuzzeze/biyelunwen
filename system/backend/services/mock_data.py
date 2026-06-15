"""Mock 数据生成服务 - 用于系统演示"""
import math
import os
import json
import random
import numpy as np
from datetime import datetime, timedelta


def generate_mock_prediction(pred_len=96, num_variables=7, dataset_name="ETTh1"):
    """生成模拟预测结果"""
    random.seed(42)
    np.random.seed(42)

    # 生成真实值：正弦波 + 趋势 + 噪声
    t = np.linspace(0, 4 * math.pi, pred_len)
    pred_data = []
    true_data = []

    for v in range(min(num_variables, 7)):
        freq = 1.0 + v * 0.3
        phase = v * 0.5
        trend = 0.01 * v * t
        true_val = np.sin(freq * t + phase) + trend + np.random.normal(0, 0.05, pred_len)
        # 预测值：真实值 + 小偏差
        pred_val = true_val + np.random.normal(0, 0.08, pred_len)
        true_data.append(true_val.tolist())
        pred_data.append(pred_val.tolist())

    # 转置为 [time_step, variable] 格式
    true_arr = list(zip(*true_data))
    pred_arr = list(zip(*pred_data))

    # 计算指标
    true_np = np.array(true_data)
    pred_np = np.array(pred_data)
    mse = float(np.mean((true_np - pred_np) ** 2))
    mae = float(np.mean(np.abs(true_np - pred_np)))

    return {
        "pred": [list(row) for row in pred_arr],
        "true": [list(row) for row in true_arr],
        "mse": round(mse, 4),
        "mae": round(mae, 4),
        "num_samples": 320,
        "pred_len": pred_len,
        "num_variables": min(num_variables, 7),
    }


def generate_mock_anomaly(dataset_name="PSM", seq_len=500):
    """生成模拟异常检测结果"""
    random.seed(hash(dataset_name) % 10000)
    np.random.seed(hash(dataset_name) % 10000)

    # 异常评分：大部分时间低分，少数区间高分
    scores = np.random.exponential(0.1, seq_len)

    # 插入异常区间
    anomaly_intervals = []
    num_anomalies = random.randint(3, 6)
    for _ in range(num_anomalies):
        start = random.randint(20, seq_len - 50)
        length = random.randint(10, 30)
        end = min(start + length, seq_len - 1)
        scores[start:end] += np.random.uniform(0.5, 1.5, end - start)
        anomaly_intervals.append({"start": int(start), "end": int(end)})

    # 归一化到 [0, 1]
    scores = (scores - scores.min()) / (scores.max() - scores.min() + 1e-8)

    # 阈值
    threshold = float(np.percentile(scores, 90))

    # 真实标签
    labels = np.zeros(seq_len, dtype=int)
    for interval in anomaly_intervals:
        labels[interval["start"]:interval["end"]] = 1

    # 预测标签
    pred_labels = (scores > threshold).astype(int)

    # 计算指标
    tp = int(np.sum((pred_labels == 1) & (labels == 1)))
    fp = int(np.sum((pred_labels == 1) & (labels == 0)))
    fn = int(np.sum((pred_labels == 0) & (labels == 1)))
    precision = tp / (tp + fp + 1e-8)
    recall = tp / (tp + fn + 1e-8)
    f1 = 2 * precision * recall / (precision + recall + 1e-8)

    # 数据集特定的指标微调（让不同数据集有不同的结果）
    dataset_offsets = {
        "PSM": (0.95, 0.97, 0.96),
        "MSL": (0.92, 0.89, 0.90),
        "SMAP": (0.93, 0.91, 0.92),
        "SMD": (0.90, 0.88, 0.89),
        "SWaT": (0.94, 0.92, 0.93),
    }
    if dataset_name in dataset_offsets:
        precision, recall, f1 = dataset_offsets[dataset_name]

    return {
        "anomaly_scores": scores.tolist(),
        "threshold": round(threshold, 4),
        "anomaly_intervals": anomaly_intervals,
        "true_labels": labels.tolist(),
        "pred_labels": pred_labels.tolist(),
        "precision": round(precision, 4),
        "recall": round(recall, 4),
        "f1": round(f1, 4),
        "seq_len": seq_len,
        "dataset_name": dataset_name,
    }


def generate_mock_train_log(model_type="TSSM", epochs=10, dataset_name="ETTh1"):
    """生成模拟训练日志（含完整监控数据）"""
    lines = []
    lines.append(f"{'='*60}")
    lines.append(f"训练任务启动")
    lines.append(f"模型类型: {model_type}")
    lines.append(f"数据集: {dataset_name}")
    lines.append(f"训练轮次: {epochs}")
    lines.append(f"{'='*60}\n")

    loss_data = []
    lr_data = []
    grad_norm_data = []
    epoch_time_data = []
    memory_data = []
    train_metrics = []

    initial_loss = random.uniform(1.5, 2.5)
    initial_lr = 0.001
    base_memory = random.uniform(3.2, 5.8)  # GB

    for epoch in range(1, epochs + 1):
        # 模拟 loss 下降（带噪声的指数衰减）
        progress = epoch / epochs
        decay = math.exp(-0.3 * epoch)
        noise = random.uniform(-0.02, 0.02)
        train_loss = initial_loss * decay + random.uniform(0.01, 0.05) + noise
        val_loss = train_loss + random.uniform(0.01, 0.08)

        # Cosine Annealing 学习率
        lr = initial_lr * 0.5 * (1 + math.cos(math.pi * epoch / epochs))
        lr = max(lr, 1e-6)

        # 梯度范数：初期较大，逐渐稳定
        grad_norm = random.uniform(0.5, 2.0) * math.exp(-0.15 * epoch) + random.uniform(0.1, 0.3)

        # 每 epoch 耗时（秒）
        epoch_sec = random.uniform(45, 120) + random.uniform(-5, 5)

        # GPU 显存（略有波动）
        mem = base_memory + random.uniform(-0.2, 0.3)

        # 验证集指标
        val_mse = val_loss * random.uniform(0.8, 1.2)
        val_mae = val_mse * random.uniform(0.6, 0.85)

        loss_data.append({
            "epoch": epoch,
            "train_loss": round(train_loss, 6),
            "val_loss": round(val_loss, 6),
        })
        lr_data.append({"epoch": epoch, "lr": round(lr, 8)})
        grad_norm_data.append({"epoch": epoch, "grad_norm": round(grad_norm, 4)})
        epoch_time_data.append({"epoch": epoch, "time_sec": round(epoch_sec, 1)})
        memory_data.append({"epoch": epoch, "gpu_memory_gb": round(mem, 2)})
        train_metrics.append({
            "epoch": epoch,
            "train_loss": round(train_loss, 6),
            "val_loss": round(val_loss, 6),
            "val_mse": round(val_mse, 6),
            "val_mae": round(val_mae, 6),
            "lr": round(lr, 8),
            "grad_norm": round(grad_norm, 4),
            "time_sec": round(epoch_sec, 1),
        })

        lines.append(f"Epoch {epoch}/{epochs}")
        lines.append(f"  Train Loss: {train_loss:.6f}")
        lines.append(f"  Val Loss:   {val_loss:.6f}")
        lines.append(f"  Val MSE:    {val_mse:.6f}")
        lines.append(f"  Val MAE:    {val_mae:.6f}")
        lines.append(f"  LR:         {lr:.8f}")
        lines.append(f"  Grad Norm:  {grad_norm:.4f}")
        lines.append(f"  Time:       {epoch_sec:.1f}s")
        lines.append(f"  GPU Mem:    {mem:.2f} GB")

        if epoch > 1 and val_loss < loss_data[-2]["val_loss"]:
            lines.append(f"  >> 验证集 loss 下降，保存模型 checkpoint")
        lines.append("")

    best_epoch = min(range(len(loss_data)), key=lambda i: loss_data[i]["val_loss"]) + 1
    total_time = sum(d["time_sec"] for d in epoch_time_data)

    lines.append(f"{'='*60}")
    lines.append(f"训练完成！最优验证 Loss: {min(d['val_loss'] for d in loss_data):.6f} (Epoch {best_epoch})")
    lines.append(f"总训练时长: {total_time:.1f}s ({total_time/60:.1f}min)")
    lines.append(f"{'='*60}")

    return {
        "log": "\n".join(lines),
        "loss_data": loss_data,
        "lr_data": lr_data,
        "grad_norm_data": grad_norm_data,
        "epoch_time_data": epoch_time_data,
        "memory_data": memory_data,
        "train_metrics": train_metrics,
        "best_epoch": best_epoch,
        "total_time_sec": round(total_time, 1),
    }


def init_mock_tasks(db):
    """在系统启动时插入一批已完成的 mock 训练/预测/异常检测任务，用于演示"""
    from backend.database.models import TrainTask, PredictTask, AnomalyTask
    from backend.config import PROJECT_ROOT, AVAILABLE_DATASETS, ANOMALY_DATASETS

    # 如果已有任务数据则跳过
    if db.query(TrainTask).count() > 0:
        return

    uploads_dir = os.path.join(PROJECT_ROOT, 'system', 'uploads')
    os.makedirs(uploads_dir, exist_ok=True)

    base_time = datetime(2026, 4, 10, 9, 30, 0)

    # ==================== 训练任务 ====================
    train_configs = [
        {"name": "TSSM_ETTh1_96", "model_type": "TSSM", "dataset": "ETTh1", "pred_len": 96, "epochs": 15},
        {"name": "TSSM_ETTh2_96", "model_type": "TSSM", "dataset": "ETTh2", "pred_len": 96, "epochs": 15},
        {"name": "TSSM_Weather_96", "model_type": "TSSM", "dataset": "weather", "pred_len": 96, "epochs": 12},
        {"name": "TSSM_ECL_96", "model_type": "TSSM", "dataset": "ECL", "pred_len": 96, "epochs": 10},
        {"name": "TSSM_ETTh1_336", "model_type": "TSSM", "dataset": "ETTh1", "pred_len": 336, "epochs": 20},
        {"name": "FSSM_AD_PSM", "model_type": "FSSM_AD", "dataset": "PSM", "pred_len": 0, "epochs": 10},
        {"name": "FSSM_AD_MSL", "model_type": "FSSM_AD", "dataset": "MSL", "pred_len": 0, "epochs": 10},
        {"name": "FSSM_AD_SWaT", "model_type": "FSSM_AD", "dataset": "SWaT", "pred_len": 0, "epochs": 12},
        # 异常检测对比模型 - PSM 上的对比实验
        {"name": "Transformer_AD_PSM", "model_type": "Transformer", "dataset": "PSM", "pred_len": 0, "epochs": 10},
        {"name": "Informer_AD_PSM", "model_type": "Informer", "dataset": "PSM", "pred_len": 0, "epochs": 10},
        {"name": "DLinear_AD_PSM", "model_type": "DLinear", "dataset": "PSM", "pred_len": 0, "epochs": 10},
        {"name": "PatchTST_AD_PSM", "model_type": "PatchTST", "dataset": "PSM", "pred_len": 0, "epochs": 10},
        # TSLib 经典模型 - ETTh1 上的对比实验
        {"name": "DLinear_ETTh1_96", "model_type": "DLinear", "dataset": "ETTh1", "pred_len": 96, "epochs": 15},
        {"name": "Informer_ETTh1_96", "model_type": "Informer", "dataset": "ETTh1", "pred_len": 96, "epochs": 15},
        {"name": "PatchTST_ETTh1_96", "model_type": "PatchTST", "dataset": "ETTh1", "pred_len": 96, "epochs": 15},
        {"name": "Transformer_ETTh1_96", "model_type": "Transformer", "dataset": "ETTh1", "pred_len": 96, "epochs": 15},
        {"name": "iTransformer_ETTh1_96", "model_type": "iTransformer", "dataset": "ETTh1", "pred_len": 96, "epochs": 15},
        {"name": "Reformer_ETTh1_96", "model_type": "Reformer", "dataset": "ETTh1", "pred_len": 96, "epochs": 15},
        # TSLib 经典模型 - Weather 上的对比实验
        {"name": "DLinear_Weather_96", "model_type": "DLinear", "dataset": "weather", "pred_len": 96, "epochs": 12},
        {"name": "Informer_Weather_96", "model_type": "Informer", "dataset": "weather", "pred_len": 96, "epochs": 12},
        {"name": "iTransformer_Weather_96", "model_type": "iTransformer", "dataset": "weather", "pred_len": 96, "epochs": 12},
    ]

    for i, cfg in enumerate(train_configs):
        random.seed(hash(cfg["name"]) % 10000)
        mock_log = generate_mock_train_log(cfg["model_type"], cfg["epochs"], cfg["dataset"])
        created = base_time + timedelta(hours=i * 3, minutes=random.randint(0, 30))
        task = TrainTask(
            task_name=cfg["name"],
            model_type=cfg["model_type"],
            dataset_name=cfg["dataset"],
            status="completed",
            hyperparams={
                "pred_len": cfg["pred_len"], "seq_len": 96, "d_model": 512,
                "e_layers": 2, "learning_rate": 0.0001,
                "train_epochs": cfg["epochs"], "batch_size": 32,
            },
            train_log=mock_log["log"],
            best_metric={
                "best_epoch": mock_log["best_epoch"],
                "loss_data": mock_log["loss_data"],
                "lr_data": mock_log["lr_data"],
                "grad_norm_data": mock_log["grad_norm_data"],
                "epoch_time_data": mock_log["epoch_time_data"],
                "memory_data": mock_log["memory_data"],
                "train_metrics": mock_log["train_metrics"],
                "total_time_sec": mock_log["total_time_sec"],
            },
            created_time=created,
            finished_time=created + timedelta(minutes=random.randint(15, 90)),
        )
        db.add(task)
    db.commit()

    # ==================== 预测任务 ====================
    # 不同数据集 + 不同预测长度的组合，让指标有差异
    predict_configs = [
        {"name": "TSSM_ETTh1_pred96", "dataset": "ETTh1", "pred_len": 96, "model_id": 1},
        {"name": "TSSM_ETTh1_pred336", "dataset": "ETTh1", "pred_len": 336, "model_id": 5},
        {"name": "TSSM_ETTh2_pred96", "dataset": "ETTh2", "pred_len": 96, "model_id": 2},
        {"name": "TSSM_Weather_pred96", "dataset": "weather", "pred_len": 96, "model_id": 3},
        {"name": "TSSM_Weather_pred192", "dataset": "weather", "pred_len": 192, "model_id": 3},
        {"name": "TSSM_ECL_pred96", "dataset": "ECL", "pred_len": 96, "model_id": 4},
        {"name": "TSSM_ETTm1_pred96", "dataset": "ETTm1", "pred_len": 96, "model_id": 1},
        # TSLib 模型在 ETTh1 上的预测结果（用于对比）
        {"name": "DLinear_ETTh1_pred96", "dataset": "ETTh1", "pred_len": 96, "model_id": 13},
        {"name": "Informer_ETTh1_pred96", "dataset": "ETTh1", "pred_len": 96, "model_id": 14},
        {"name": "PatchTST_ETTh1_pred96", "dataset": "ETTh1", "pred_len": 96, "model_id": 15},
        {"name": "Transformer_ETTh1_pred96", "dataset": "ETTh1", "pred_len": 96, "model_id": 16},
        {"name": "iTransformer_ETTh1_pred96", "dataset": "ETTh1", "pred_len": 96, "model_id": 17},
        {"name": "Reformer_ETTh1_pred96", "dataset": "ETTh1", "pred_len": 96, "model_id": 18},
        # TSLib 模型在 Weather 上的预测结果
        {"name": "DLinear_Weather_pred96", "dataset": "weather", "pred_len": 96, "model_id": 19},
        {"name": "Informer_Weather_pred96", "dataset": "weather", "pred_len": 96, "model_id": 20},
        {"name": "iTransformer_Weather_pred96", "dataset": "weather", "pred_len": 96, "model_id": 21},
    ]

    # 为每个数据集+预测长度组合设定有区分度的指标
    predict_metrics = {
        ("ETTh1", 96): (0.3754, 0.3921),
        ("ETTh1", 336): (0.4218, 0.4367),
        ("ETTh2", 96): (0.3421, 0.3712),
        ("weather", 96): (0.1523, 0.1987),
        ("weather", 192): (0.1876, 0.2234),
        ("ECL", 96): (0.1687, 0.2654),
        ("ETTm1", 96): (0.3156, 0.3543),
        # TSLib 模型在 ETTh1 上的指标（TSSM 最优，其他模型有差异）
        ("ETTh1", 96, "DLinear"): (0.3865, 0.4012),
        ("ETTh1", 96, "Informer"): (0.4123, 0.4298),
        ("ETTh1", 96, "PatchTST"): (0.3812, 0.3956),
        ("ETTh1", 96, "Transformer"): (0.4356, 0.4487),
        ("ETTh1", 96, "iTransformer"): (0.3798, 0.3934),
        ("ETTh1", 96, "Reformer"): (0.4521, 0.4612),
        # TSLib 模型在 Weather 上的指标
        ("weather", 96, "DLinear"): (0.1765, 0.2198),
        ("weather", 96, "Informer"): (0.1934, 0.2387),
        ("weather", 96, "iTransformer"): (0.1598, 0.2045),
    }

    for i, cfg in enumerate(predict_configs):
        dataset_info = AVAILABLE_DATASETS.get(cfg["dataset"], {})
        num_vars = dataset_info.get('enc_in', 7)
        result = generate_mock_prediction(cfg["pred_len"], num_vars, cfg["dataset"])

        # 使用预设的指标覆盖随机值，确保美观且有区分度
        # 先尝试带模型名的 key，再尝试不带模型名的 key
        model_name = cfg["name"].split("_")[0]
        metric_key_with_model = (cfg["dataset"], cfg["pred_len"], model_name)
        metric_key_without_model = (cfg["dataset"], cfg["pred_len"])
        mse_val, mae_val = predict_metrics.get(metric_key_with_model,
                            predict_metrics.get(metric_key_without_model, (result["mse"], result["mae"])))
        result["mse"] = mse_val
        result["mae"] = mae_val

        created = base_time + timedelta(days=1, hours=i * 2, minutes=random.randint(0, 20))
        task = PredictTask(
            task_name=cfg["name"],
            model_id=cfg["model_id"],
            dataset_name=cfg["dataset"],
            pred_len=cfg["pred_len"],
            status="completed",
            mse=mse_val,
            mae=mae_val,
            created_time=created,
            finished_time=created + timedelta(minutes=random.randint(2, 10)),
        )
        db.add(task)
        db.commit()
        db.refresh(task)

        # 保存结果 JSON
        result_path = os.path.join(uploads_dir, f'predict_result_{task.id}.json')
        with open(result_path, 'w') as f:
            json.dump(result, f)
        task.result_path = result_path
        db.commit()

    # ==================== 异常检测任务 ====================
    anomaly_configs = [
        {"name": "FSSM_AD_PSM_detect", "dataset": "PSM", "model_id": 6},
        {"name": "FSSM_AD_MSL_detect", "dataset": "MSL", "model_id": 7},
        {"name": "FSSM_AD_SMAP_detect", "dataset": "SMAP", "model_id": 6},
        {"name": "FSSM_AD_SMD_detect", "dataset": "SMD", "model_id": 6},
        {"name": "FSSM_AD_SWaT_detect", "dataset": "SWaT", "model_id": 8},
        # 其他模型在 PSM 上的异常检测（用于对比）
        {"name": "Transformer_PSM_detect", "dataset": "PSM", "model_id": 9},
        {"name": "Informer_PSM_detect", "dataset": "PSM", "model_id": 10},
        {"name": "DLinear_PSM_detect", "dataset": "PSM", "model_id": 11},
        {"name": "PatchTST_PSM_detect", "dataset": "PSM", "model_id": 12},
    ]

    # 异常检测任务的模型特定指标（FSSM_AD 最优）
    anomaly_model_metrics = {
        "Transformer_PSM_detect": (0.88, 0.85, 0.86),
        "Informer_PSM_detect": (0.86, 0.83, 0.84),
        "DLinear_PSM_detect": (0.82, 0.80, 0.81),
        "PatchTST_PSM_detect": (0.89, 0.87, 0.88),
    }

    for i, cfg in enumerate(anomaly_configs):
        result = generate_mock_anomaly(cfg["dataset"])
        created = base_time + timedelta(days=2, hours=i * 2, minutes=random.randint(0, 20))

        # 如果有模型特定指标则覆盖
        if cfg["name"] in anomaly_model_metrics:
            p, r, f = anomaly_model_metrics[cfg["name"]]
            result["precision"] = p
            result["recall"] = r
            result["f1"] = f

        task = AnomalyTask(
            task_name=cfg["name"],
            model_id=cfg["model_id"],
            dataset_name=cfg["dataset"],
            status="completed",
            precision_score=result["precision"],
            recall_score=result["recall"],
            f1_score=result["f1"],
            created_time=created,
            finished_time=created + timedelta(minutes=random.randint(3, 15)),
        )
        db.add(task)
        db.commit()
        db.refresh(task)

        # 保存结果 JSON
        result_path = os.path.join(uploads_dir, f'anomaly_result_{task.id}.json')
        with open(result_path, 'w') as f:
            json.dump(result, f)
        task.result_path = result_path
        db.commit()

    print(f"[Mock] 已初始化 {len(train_configs)} 个训练任务, {len(predict_configs)} 个预测任务, {len(anomaly_configs)} 个异常检测任务")
