"""训练服务"""
import json
from datetime import datetime
from sqlalchemy.orm import Session
from backend.database.models import TrainTask
from backend.services.mock_data import generate_mock_train_log

def get_all_train_tasks(db: Session):
    """获取所有训练任务"""
    return db.query(TrainTask).order_by(TrainTask.created_time.desc()).all()

def get_train_task_by_id(db: Session, task_id: int):
    """根据 ID 获取训练任务"""
    return db.query(TrainTask).filter(TrainTask.id == task_id).first()

def delete_train_task(db: Session, task_id: int):
    """删除训练任务"""
    task = db.query(TrainTask).filter(TrainTask.id == task_id).first()
    if not task:
        return False
    db.delete(task)
    db.commit()
    return True

def start_train_task(db: Session, task_name: str, model_type: str, dataset_name: str, hyperparams: dict):
    """创建并启动训练任务（使用 mock 数据）"""
    train_epochs = hyperparams.get('train_epochs', 10)

    # 生成 mock 训练日志
    mock_result = generate_mock_train_log(
        model_type=model_type,
        epochs=train_epochs,
        dataset_name=dataset_name,
    )

    task = TrainTask(
        task_name=task_name,
        model_type=model_type,
        dataset_name=dataset_name,
        status="completed",
        hyperparams=hyperparams,
        train_log=mock_result["log"],
        best_metric={
            "best_epoch": mock_result["best_epoch"],
            "loss_data": mock_result["loss_data"],
        },
    )
    task.finished_time = datetime.now()
    db.add(task)
    db.commit()
    db.refresh(task)
    return task