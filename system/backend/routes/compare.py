"""实验对比 API 路由"""
import os
import json
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from typing import List
from sqlalchemy.orm import Session
from sqlalchemy import distinct
from backend.database.models import get_db, PredictTask, AnomalyTask

router = APIRouter(prefix="/api/compare", tags=["实验对比"])


class CompareRequest(BaseModel):
    task_ids: List[int]


@router.get("/datasets")
def get_compare_datasets(task_type: str = "predict", db: Session = Depends(get_db)):
    """获取有已完成任务的数据集列表"""
    if task_type == "predict":
        datasets = db.query(distinct(PredictTask.dataset_name)).filter(
            PredictTask.status == "completed"
        ).all()
    elif task_type == "anomaly":
        datasets = db.query(distinct(AnomalyTask.dataset_name)).filter(
            AnomalyTask.status == "completed"
        ).all()
    else:
        raise HTTPException(status_code=400, detail="task_type 必须为 predict 或 anomaly")
    return [d[0] for d in datasets]


@router.get("/predict/candidates")
def get_predict_candidates(dataset_name: str, db: Session = Depends(get_db)):
    """获取指定数据集下所有已完成的预测任务"""
    tasks = db.query(PredictTask).filter(
        PredictTask.dataset_name == dataset_name,
        PredictTask.status == "completed",
    ).order_by(PredictTask.created_time.desc()).all()
    return [
        {
            "id": t.id,
            "task_name": t.task_name,
            "model_id": t.model_id,
            "dataset_name": t.dataset_name,
            "pred_len": t.pred_len,
            "mse": t.mse,
            "mae": t.mae,
        }
        for t in tasks
    ]


@router.post("/predict")
def compare_predict_tasks(req: CompareRequest, db: Session = Depends(get_db)):
    """对比多个预测任务的结果"""
    if len(req.task_ids) < 2:
        raise HTTPException(status_code=400, detail="至少选择 2 个任务进行对比")
    if len(req.task_ids) > 6:
        raise HTTPException(status_code=400, detail="最多选择 6 个任务进行对比")

    tasks = db.query(PredictTask).filter(PredictTask.id.in_(req.task_ids)).all()
    if len(tasks) != len(req.task_ids):
        raise HTTPException(status_code=404, detail="部分任务不存在")

    # 合理性校验：所有任务必须属于同一个数据集
    dataset_names = set(t.dataset_name for t in tasks)
    if len(dataset_names) > 1:
        raise HTTPException(status_code=400, detail=f"对比任务必须属于同一数据集，当前包含: {', '.join(dataset_names)}")

    # pred_len 不同时返回警告
    pred_lens = set(t.pred_len for t in tasks)
    warning = None
    if len(pred_lens) > 1:
        warning = f"注意：所选任务的预测长度不一致 ({', '.join(str(p) for p in sorted(pred_lens))})，对比结果可能不完全公平"

    results = []
    for t in tasks:
        result_data = None
        if t.result_path and os.path.exists(t.result_path):
            with open(t.result_path, 'r') as f:
                result_data = json.load(f)
        results.append({
            "id": t.id,
            "task_name": t.task_name,
            "dataset_name": t.dataset_name,
            "pred_len": t.pred_len,
            "mse": t.mse,
            "mae": t.mae,
            "result_data": result_data,
        })

    return {"results": results, "warning": warning}


@router.get("/anomaly/candidates")
def get_anomaly_candidates(dataset_name: str, db: Session = Depends(get_db)):
    """获取指定数据集下所有已完成的异常检测任务"""
    tasks = db.query(AnomalyTask).filter(
        AnomalyTask.dataset_name == dataset_name,
        AnomalyTask.status == "completed",
    ).order_by(AnomalyTask.created_time.desc()).all()
    return [
        {
            "id": t.id,
            "task_name": t.task_name,
            "model_id": t.model_id,
            "dataset_name": t.dataset_name,
            "precision_score": t.precision_score,
            "recall_score": t.recall_score,
            "f1_score": t.f1_score,
        }
        for t in tasks
    ]


@router.post("/anomaly")
def compare_anomaly_tasks(req: CompareRequest, db: Session = Depends(get_db)):
    """对比多个异常检测任务的结果"""
    if len(req.task_ids) < 2:
        raise HTTPException(status_code=400, detail="至少选择 2 个任务进行对比")
    if len(req.task_ids) > 6:
        raise HTTPException(status_code=400, detail="最多选择 6 个任务进行对比")

    tasks = db.query(AnomalyTask).filter(AnomalyTask.id.in_(req.task_ids)).all()
    if len(tasks) != len(req.task_ids):
        raise HTTPException(status_code=404, detail="部分任务不存在")

    # 合理性校验：所有任务必须属于同一个数据集
    dataset_names = set(t.dataset_name for t in tasks)
    if len(dataset_names) > 1:
        raise HTTPException(status_code=400, detail=f"对比任务必须属于同一数据集，当前包含: {', '.join(dataset_names)}")

    results = []
    for t in tasks:
        result_data = None
        if t.result_path and os.path.exists(t.result_path):
            with open(t.result_path, 'r') as f:
                result_data = json.load(f)
        results.append({
            "id": t.id,
            "task_name": t.task_name,
            "dataset_name": t.dataset_name,
            "precision": t.precision_score,
            "recall": t.recall_score,
            "f1": t.f1_score,
            "result_data": result_data,
        })

    return {"results": results}
