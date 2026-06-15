"""模型管理 API 路由"""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from typing import Optional
from sqlalchemy.orm import Session
from backend.database.models import get_db
from backend.services import model_service

router = APIRouter(prefix="/api/models", tags=["模型管理"])


@router.get("")
def list_models(db: Session = Depends(get_db)):
    """获取模型列表"""
    models = model_service.get_all_models(db)
    return [
        {
            "id": m.id,
            "model_name": m.model_name,
            "model_type": m.model_type,
            "dataset_name": m.dataset_name,
            "pred_len": m.pred_len,
            "d_model": m.d_model,
            "e_layers": m.e_layers,
            "is_builtin": m.is_builtin,
            "created_time": m.created_time.isoformat() if m.created_time else None,
        }
        for m in models
    ]


@router.get("/{model_id}")
def get_model(model_id: int, db: Session = Depends(get_db)):
    """获取模型详情"""
    m = model_service.get_model_by_id(db, model_id)
    if not m:
        raise HTTPException(status_code=404, detail="模型不存在")
    return {
        "id": m.id,
        "model_name": m.model_name,
        "model_type": m.model_type,
        "weight_path": m.weight_path,
        "dataset_name": m.dataset_name,
        "pred_len": m.pred_len,
        "d_model": m.d_model,
        "e_layers": m.e_layers,
        "hyperparams": m.hyperparams,
        "is_builtin": m.is_builtin,
        "created_time": m.created_time.isoformat() if m.created_time else None,
    }


@router.post("/scan")
def scan_checkpoints(db: Session = Depends(get_db)):
    """扫描 checkpoints 目录，自动导入已有模型"""
    imported = model_service.scan_checkpoints(db)
    return {"imported": imported, "count": len(imported)}


@router.post("/upload-weight")
async def upload_weight(
    model_name: str = Form(...),
    architecture_id: int = Form(...),
    dataset_name: str = Form(""),
    pred_len: int = Form(0),
    d_model: int = Form(0),
    e_layers: int = Form(0),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """上传模型权重文件（.pth）"""
    if not file.filename.endswith(('.pth', '.pt', '.ckpt', '.bin')):
        raise HTTPException(status_code=400, detail="仅支持 .pth/.pt/.ckpt/.bin 权重文件")
    content = await file.read()
    hyperparams = {"pred_len": pred_len, "d_model": d_model, "e_layers": e_layers}
    try:
        model_info = model_service.upload_weight(
            db, model_name, architecture_id, dataset_name, content, file.filename, hyperparams
        )
        return {"id": model_info.id, "model_name": model_info.model_name, "message": "权重上传成功"}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{model_id}")
def delete_model(model_id: int, db: Session = Depends(get_db)):
    """删除模型记录"""
    success = model_service.delete_model(db, model_id)
    if not success:
        raise HTTPException(status_code=404, detail="模型不存在")
    return {"message": "删除成功"}
