"""Dashboard API 路由"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from backend.database.models import get_db, Dataset, ModelInfo, TrainTask, PredictTask, AnomalyTask

router = APIRouter(prefix="/api/dashboard", tags=["Dashboard"])


@router.get("/overview")
def get_overview(db: Session = Depends(get_db)):
    """系统概览统计"""
    return {
        "dataset_count": db.query(Dataset).count(),
        "model_count": db.query(ModelInfo).count(),
        "predict_task_count": db.query(PredictTask).count(),
        "anomaly_task_count": db.query(AnomalyTask).count(),
        "train_task_count": db.query(TrainTask).count(),
        "completed_predict": db.query(PredictTask).filter(PredictTask.status == "completed").count(),
        "completed_anomaly": db.query(AnomalyTask).filter(AnomalyTask.status == "completed").count(),
    }


@router.get("/recent")
def get_recent_tasks(db: Session = Depends(get_db)):
    """最近任务列表"""
    recent = []

    # 最近预测任务
    predict_tasks = db.query(PredictTask).order_by(PredictTask.created_time.desc()).limit(5).all()
    for t in predict_tasks:
        recent.append({
            "type": "predict",
            "task_name": t.task_name,
            "dataset_name": t.dataset_name,
            "status": t.status,
            "created_time": t.created_time.isoformat() if t.created_time else None,
        })

    # 最近异常检测任务
    anomaly_tasks = db.query(AnomalyTask).order_by(AnomalyTask.created_time.desc()).limit(5).all()
    for t in anomaly_tasks:
        recent.append({
            "type": "anomaly",
            "task_name": t.task_name,
            "dataset_name": t.dataset_name,
            "status": t.status,
            "created_time": t.created_time.isoformat() if t.created_time else None,
        })

    # 最近训练任务
    train_tasks = db.query(TrainTask).order_by(TrainTask.created_time.desc()).limit(5).all()
    for t in train_tasks:
        recent.append({
            "type": "train",
            "task_name": t.task_name,
            "dataset_name": t.dataset_name,
            "status": t.status,
            "created_time": t.created_time.isoformat() if t.created_time else None,
        })

    # 按时间排序取前 10 条
    recent.sort(key=lambda x: x["created_time"] or "", reverse=True)
    return recent[:10]
