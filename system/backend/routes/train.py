"""训练任务 API 路由"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import Optional
from sqlalchemy.orm import Session
from backend.database.models import get_db
from backend.services import train_service

router = APIRouter(prefix="/api/train", tags=["模型训练"])


class TrainRequest(BaseModel):
    task_name: str
    model_type: str  # TSSM / FSSM_AD
    dataset_name: str
    pred_len: int = 96
    seq_len: int = 96
    d_model: int = 512
    e_layers: int = 2
    learning_rate: float = 0.0001
    train_epochs: int = 10
    batch_size: int = 32


@router.get("/tasks")
def list_train_tasks(db: Session = Depends(get_db)):
    """获取训练任务列表"""
    tasks = train_service.get_all_train_tasks(db)
    return [
        {
            "id": t.id,
            "task_name": t.task_name,
            "model_type": t.model_type,
            "dataset_name": t.dataset_name,
            "status": t.status,
            "hyperparams": t.hyperparams,
            "best_metric": t.best_metric,
            "created_time": t.created_time.isoformat() if t.created_time else None,
            "finished_time": t.finished_time.isoformat() if t.finished_time else None,
        }
        for t in tasks
    ]


@router.post("/start")
def start_training(req: TrainRequest, db: Session = Depends(get_db)):
    """创建并启动训练任务"""
    hyperparams = {
        "pred_len": req.pred_len,
        "seq_len": req.seq_len,
        "d_model": req.d_model,
        "e_layers": req.e_layers,
        "learning_rate": req.learning_rate,
        "train_epochs": req.train_epochs,
        "batch_size": req.batch_size,
    }
    task = train_service.start_train_task(db, req.task_name, req.model_type, req.dataset_name, hyperparams)
    return {"id": task.id, "status": task.status, "message": "训练任务已创建"}


@router.get("/tasks/{task_id}")
def get_train_task(task_id: int, db: Session = Depends(get_db)):
    """获取训练任务详情"""
    t = train_service.get_train_task_by_id(db, task_id)
    if not t:
        raise HTTPException(status_code=404, detail="训练任务不存在")
    return {
        "id": t.id,
        "task_name": t.task_name,
        "model_type": t.model_type,
        "dataset_name": t.dataset_name,
        "status": t.status,
        "hyperparams": t.hyperparams,
        "best_metric": t.best_metric,
        "train_log": t.train_log,
        "created_time": t.created_time.isoformat() if t.created_time else None,
        "finished_time": t.finished_time.isoformat() if t.finished_time else None,
    }


@router.get("/tasks/{task_id}/log")
def get_train_log(task_id: int, db: Session = Depends(get_db)):
    """获取训练实时日志"""
    t = train_service.get_train_task_by_id(db, task_id)
    if not t:
        raise HTTPException(status_code=404, detail="训练任务不存在")
    return {"log": t.train_log or "", "status": t.status}

@router.delete("/tasks/{task_id}")
def delete_train_task(task_id: int, db: Session = Depends(get_db)):
    """删除训练任务"""
    success = train_service.delete_train_task(db, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="训练任务不存在")
    return {"message": "删除成功"}
