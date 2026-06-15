"""异常检测 API 路由"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.database.models import get_db
from backend.services import anomaly_service

router = APIRouter(prefix="/api/anomaly", tags=["异常检测"])


class AnomalyRequest(BaseModel):
    task_name: str
    model_id: int = 0
    dataset_name: str = "PSM"


@router.get("/tasks")
def list_anomaly_tasks(db: Session = Depends(get_db)):
    """获取异常检测任务列表"""
    tasks = anomaly_service.get_all_anomaly_tasks(db)
    return [
        {
            "id": t.id,
            "task_name": t.task_name,
            "model_id": t.model_id,
            "dataset_name": t.dataset_name,
            "status": t.status,
            "precision": t.precision_score,
            "recall": t.recall_score,
            "f1": t.f1_score,
            "created_time": t.created_time.isoformat() if t.created_time else None,
            "finished_time": t.finished_time.isoformat() if t.finished_time else None,
        }
        for t in tasks
    ]


@router.post("/start")
def start_anomaly(req: AnomalyRequest, db: Session = Depends(get_db)):
    """创建并启动异常检测任务"""
    task = anomaly_service.start_anomaly_task(db, req.task_name, req.model_id, req.dataset_name)
    return {"id": task.id, "status": task.status, "message": "异常检测任务已创建"}


@router.get("/tasks/{task_id}")
def get_anomaly_task(task_id: int, db: Session = Depends(get_db)):
    """获取异常检测任务详情"""
    t = anomaly_service.get_anomaly_task_by_id(db, task_id)
    if not t:
        raise HTTPException(status_code=404, detail="异常检测任务不存在")
    return {
        "id": t.id,
        "task_name": t.task_name,
        "model_id": t.model_id,
        "dataset_name": t.dataset_name,
        "status": t.status,
        "precision": t.precision_score,
        "recall": t.recall_score,
        "f1": t.f1_score,
        "created_time": t.created_time.isoformat() if t.created_time else None,
        "finished_time": t.finished_time.isoformat() if t.finished_time else None,
    }


@router.get("/tasks/{task_id}/result")
def get_anomaly_result(task_id: int, db: Session = Depends(get_db)):
    """获取异常检测结果数据"""
    result = anomaly_service.get_anomaly_result(db, task_id)
    if not result:
        raise HTTPException(status_code=404, detail="异常检测结果不存在")
    return result

@router.delete("/tasks/{task_id}")
def delete_anomaly_task(task_id: int, db: Session = Depends(get_db)):
    """删除异常检测任务"""
    success = anomaly_service.delete_anomaly_task(db, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="异常检测任务不存在")
    return {"message": "删除成功"}
