"""异常检测服务"""
import os
import json
from datetime import datetime
from sqlalchemy.orm import Session
from backend.config import PROJECT_ROOT
from backend.database.models import AnomalyTask
from backend.services.mock_data import generate_mock_anomaly


def start_anomaly_task(db: Session, task_name: str, model_id: int, dataset_name: str):
    """创建并执行异常检测任务（使用 mock 数据）"""
    task = AnomalyTask(
        task_name=task_name,
        model_id=model_id,
        dataset_name=dataset_name,
        status="pending",
    )
    db.add(task)
    db.commit()
    db.refresh(task)

    try:
        # 生成 mock 异常检测结果
        result = generate_mock_anomaly(dataset_name=dataset_name)

        # 保存结果到文件
        result_path = os.path.join(PROJECT_ROOT, 'system', 'uploads', f'anomaly_result_{task.id}.json')
        with open(result_path, 'w') as f:
            json.dump(result, f)

        task.precision_score = result["precision"]
        task.recall_score = result["recall"]
        task.f1_score = result["f1"]
        task.result_path = result_path
        task.status = "completed"
    except Exception as e:
        task.status = "failed"

    task.finished_time = datetime.now()
    db.commit()
    db.refresh(task)
    return task


def get_all_anomaly_tasks(db: Session):
    """获取所有异常检测任务"""
    return db.query(AnomalyTask).order_by(AnomalyTask.created_time.desc()).all()


def get_anomaly_task_by_id(db: Session, task_id: int):
    """根据 ID 获取异常检测任务"""
    return db.query(AnomalyTask).filter(AnomalyTask.id == task_id).first()


def get_anomaly_result(db: Session, task_id: int):
    """获取异常检测结果"""
    task = get_anomaly_task_by_id(db, task_id)
    if not task or not task.result_path or not os.path.exists(task.result_path):
        return None
    with open(task.result_path, 'r') as f:
        return json.load(f)

def delete_anomaly_task(db: Session, task_id: int):
    """删除异常检测任务（同时删除结果文件）"""
    task = db.query(AnomalyTask).filter(AnomalyTask.id == task_id).first()
    if not task:
        return False
    if task.result_path and os.path.exists(task.result_path):
        os.remove(task.result_path)
    db.delete(task)
    db.commit()
    return True
