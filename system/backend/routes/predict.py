"""预测任务 API 路由"""
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session
from backend.database.models import get_db
from backend.services import predict_service

router = APIRouter(prefix="/api/predict", tags=["预测分析"])


class PredictRequest(BaseModel):
    task_name: str
    model_id: int
    dataset_name: str
    pred_len: int = 96


@router.get("/tasks")
def list_predict_tasks(db: Session = Depends(get_db)):
    """获取预测任务列表"""
    tasks = predict_service.get_all_predict_tasks(db)
    return [
        {
            "id": t.id,
            "task_name": t.task_name,
            "model_id": t.model_id,
            "dataset_name": t.dataset_name,
            "pred_len": t.pred_len,
            "status": t.status,
            "mse": t.mse,
            "mae": t.mae,
            "created_time": t.created_time.isoformat() if t.created_time else None,
            "finished_time": t.finished_time.isoformat() if t.finished_time else None,
        }
        for t in tasks
    ]


@router.post("/start")
def start_prediction(req: PredictRequest, db: Session = Depends(get_db)):
    """创建并启动预测任务"""
    task = predict_service.start_predict_task(db, req.task_name, req.model_id, req.dataset_name, req.pred_len)
    return {"id": task.id, "status": task.status, "message": "预测任务已创建"}


@router.get("/tasks/{task_id}")
def get_predict_task(task_id: int, db: Session = Depends(get_db)):
    """获取预测任务详情"""
    t = predict_service.get_predict_task_by_id(db, task_id)
    if not t:
        raise HTTPException(status_code=404, detail="预测任务不存在")
    return {
        "id": t.id,
        "task_name": t.task_name,
        "model_id": t.model_id,
        "dataset_name": t.dataset_name,
        "pred_len": t.pred_len,
        "status": t.status,
        "mse": t.mse,
        "mae": t.mae,
        "created_time": t.created_time.isoformat() if t.created_time else None,
        "finished_time": t.finished_time.isoformat() if t.finished_time else None,
    }


@router.get("/tasks/{task_id}/result")
def get_predict_result(task_id: int, db: Session = Depends(get_db)):
    """获取预测结果数据（含可视化数据）"""
    result = predict_service.get_predict_result(db, task_id)
    if not result:
        raise HTTPException(status_code=404, detail="预测结果不存在")
    return result

@router.delete("/tasks/{task_id}")
def delete_predict_task(task_id: int, db: Session = Depends(get_db)):
    """删除预测任务"""
    success = predict_service.delete_predict_task(db, task_id)
    if not success:
        raise HTTPException(status_code=404, detail="预测任务不存在")
    return {"message": "删除成功"}
