"""数据管理服务"""
import os
import numpy as np
import pandas as pd
from sqlalchemy.orm import Session
from backend.config import AVAILABLE_DATASETS, ANOMALY_DATASETS, DATASET_UPLOAD_DIR
from backend.database.models import Dataset

def init_builtin_datasets(db: Session):
    """初始化内置数据集到数据库（预测 + 异常检测）"""
    # 预测数据集
    for name, info in AVAILABLE_DATASETS.items():
        existing = db.query(Dataset).filter(Dataset.name == name, Dataset.is_builtin == 1).first()
        if existing:
            continue
        file_path = os.path.join(info['root_path'], info['data_path'])
        if not os.path.exists(file_path):
            continue
        try:
            df = pd.read_csv(file_path)
            num_variables = len(df.columns) - 1  # 去掉 date 列
            seq_length = len(df)
        except Exception:
            num_variables = info.get('enc_in', 0)
            seq_length = 0

        dataset = Dataset(
            name=name,
            description=f"内置预测数据集 {name}",
            file_path=file_path,
            num_variables=num_variables,
            seq_length=seq_length,
            is_builtin=1,
        )
        db.add(dataset)

    # 异常检测数据集（占位记录，文件由用户后续上传）
    for name, info in ANOMALY_DATASETS.items():
        existing = db.query(Dataset).filter(Dataset.name == name, Dataset.is_builtin == 1).first()
        if existing:
            continue
        dataset = Dataset(
            name=name,
            description=info.get('description', f'异常检测数据集 {name}'),
            file_path='',
            num_variables=info.get('num_variables', 0),
            seq_length=0,
            is_builtin=1,
        )
        db.add(dataset)

    db.commit()

def get_all_datasets(db: Session):
    """获取所有数据集"""
    return db.query(Dataset).order_by(Dataset.created_time.desc()).all()


def get_dataset_by_id(db: Session, dataset_id: int):
    """根据 ID 获取数据集"""
    return db.query(Dataset).filter(Dataset.id == dataset_id).first()


def get_dataset_preview(db: Session, dataset_id: int, rows: int = 20):
    """获取数据集预览（限制最多 20 列避免浏览器卡死）"""
    dataset = get_dataset_by_id(db, dataset_id)
    if not dataset or not os.path.exists(dataset.file_path):
        return None
    df = pd.read_csv(dataset.file_path, nrows=rows)
    max_cols = 20
    all_columns = list(df.columns)
    if len(all_columns) > max_cols:
        show_columns = all_columns[:max_cols]
        df = df[show_columns]
    else:
        show_columns = all_columns
    return {
        "columns": show_columns,
        "data": df.values.tolist(),
        "total_rows": dataset.seq_length,
        "total_columns": len(all_columns),
        "num_variables": dataset.num_variables,
        "columns_truncated": len(all_columns) > max_cols,
    }


def get_dataset_statistics(db: Session, dataset_id: int):
    """获取数据集统计信息（限制统计前 30 个数值列）"""
    dataset = get_dataset_by_id(db, dataset_id)
    if not dataset or not os.path.exists(dataset.file_path):
        return None
    df = pd.read_csv(dataset.file_path)
    # 只统计数值列，最多前 30 个
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    show_cols = numeric_cols[:30]
    stats = {}
    for col in show_cols:
        stats[col] = {
            "mean": round(float(df[col].mean()), 4),
            "std": round(float(df[col].std()), 4),
            "min": round(float(df[col].min()), 4),
            "max": round(float(df[col].max()), 4),
            "missing": int(df[col].isnull().sum()),
        }
    return {
        "total_rows": len(df),
        "total_columns": len(df.columns),
        "numeric_columns": len(numeric_cols),
        "statistics": stats,
    }


def _detect_data_type_csv(df):
    """自动检测 CSV 数据集类型"""
    warnings = []
    # 检查是否有时间列
    time_cols = [c for c in df.columns if c.lower() in ('date', 'time', 'timestamp', 'datetime')]
    has_time_col = len(time_cols) > 0

    # 检查数值列
    numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
    non_numeric_cols = [c for c in df.columns if c not in numeric_cols]

    if has_time_col:
        data_type = "forecast"
        num_variables = len(numeric_cols)
    else:
        # 无时间列：如果全是数值列，可能是异常检测数据
        if len(non_numeric_cols) == 0:
            data_type = "anomaly"
            num_variables = len(df.columns)
        else:
            data_type = "forecast"
            num_variables = len(numeric_cols)

    # 检查 NaN
    nan_count = int(df.isnull().sum().sum())
    if nan_count > 0:
        warnings.append(f"数据中包含 {nan_count} 个缺失值")

    return data_type, num_variables, len(df), warnings

def _detect_data_type_npy(arr):
    """自动检测 NPY 数据集类型"""
    warnings = []
    if arr.ndim == 2:
        data_type = "anomaly"
        num_variables = arr.shape[1]
        seq_length = arr.shape[0]
    elif arr.ndim == 1:
        data_type = "anomaly"
        num_variables = 1
        seq_length = arr.shape[0]
    else:
        data_type = "unknown"
        num_variables = 0
        seq_length = 0
        warnings.append(f"不支持的数组维度: {arr.ndim}D")

    # 检查 NaN
    nan_count = int(np.isnan(arr).sum()) if np.issubdtype(arr.dtype, np.floating) else 0
    if nan_count > 0:
        warnings.append(f"数据中包含 {nan_count} 个缺失值")

    return data_type, num_variables, seq_length, warnings

def upload_dataset(db: Session, name: str, description: str, file_content: bytes, filename: str):
    """上传数据集（支持 CSV 和 NPY，自动检测类型）"""
    save_path = os.path.join(DATASET_UPLOAD_DIR, filename)
    with open(save_path, 'wb') as f:
        f.write(file_content)

    warnings = []
    data_type = "unknown"
    num_variables = 0
    seq_length = 0

    try:
        if filename.lower().endswith('.csv'):
            df = pd.read_csv(save_path)
            data_type, num_variables, seq_length, warnings = _detect_data_type_csv(df)
        elif filename.lower().endswith('.npy'):
            arr = np.load(save_path, allow_pickle=True)
            data_type, num_variables, seq_length, warnings = _detect_data_type_npy(arr)
        else:
            warnings.append(f"不支持的文件格式: {filename}")
    except Exception as e:
        warnings.append(f"文件解析失败: {str(e)}")

    dataset = Dataset(
        name=name,
        description=description,
        file_path=save_path,
        num_variables=num_variables,
        seq_length=seq_length,
        data_type=data_type,
        is_builtin=0,
    )
    db.add(dataset)
    db.commit()
    db.refresh(dataset)
    return dataset, data_type, warnings


def delete_dataset(db: Session, dataset_id: int):
    """删除数据集（内置数据集不可删除）"""
    dataset = get_dataset_by_id(db, dataset_id)
    if not dataset or dataset.is_builtin == 1:
        return False
    if os.path.exists(dataset.file_path):
        os.remove(dataset.file_path)
    db.delete(dataset)
    db.commit()
    return True
