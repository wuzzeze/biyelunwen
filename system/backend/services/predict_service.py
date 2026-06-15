"""预测服务"""
import os
import json
from datetime import datetime
from sqlalchemy.orm import Session
from backend.config import PROJECT_ROOT, AVAILABLE_DATASETS
from backend.database.models import PredictTask
from backend.services.mock_data import generate_mock_prediction


def get_all_predict_tasks(db: Session):
    """获取所有预测任务"""
    return db.query(PredictTask).order_by(PredictTask.created_time.desc()).all()

def get_predict_task_by_id(db: Session, task_id: int):
    """根据 ID 获取预测任务"""
    return db.query(PredictTask).filter(PredictTask.id == task_id).first()

def get_predict_result(db: Session, task_id: int):
    """获取预测结果"""
    task = get_predict_task_by_id(db, task_id)
    if not task or not task.result_path or not os.path.exists(task.result_path):
        return None
    with open(task.result_path, 'r') as f:
        return json.load(f)

def delete_predict_task(db: Session, task_id: int):
    """删除预测任务（同时删除结果文件）"""
    task = db.query(PredictTask).filter(PredictTask.id == task_id).first()
    if not task:
        return False
    if task.result_path and os.path.exists(task.result_path):
        os.remove(task.result_path)
    db.delete(task)
    db.commit()
    return True


def start_predict_task(db: Session, task_name: str, model_id: int, dataset_name: str, pred_len: int):
    """创建并启动预测任务（使用 mock 数据）"""
    dataset_info = AVAILABLE_DATASETS.get(dataset_name, {})
    num_variables = dataset_info.get('enc_in', 7)

    # 生成 mock 预测结果
    result = generate_mock_prediction(
        pred_len=pred_len,
        num_variables=num_variables,
        dataset_name=dataset_name,
    )

    task = PredictTask(
        task_name=task_name,
        model_id=model_id,
        dataset_name=dataset_name,
        pred_len=pred_len,
        status="completed",
        mse=result["mse"],
        mae=result["mae"],
    )

    # 保存结果到文件
    db.add(task)
    db.commit()
    db.refresh(task)

    result_path = os.path.join(PROJECT_ROOT, 'system', 'uploads', f'predict_result_{task.id}.json')
    with open(result_path, 'w') as f:
        json.dump(result, f)
    task.result_path = result_path
    task.finished_time = datetime.now()
    db.commit()
    db.refresh(task)
    return task
