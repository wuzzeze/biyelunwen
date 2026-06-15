"""数据管理 API 路由"""
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from backend.database.models import get_db
from backend.services import data_service

router = APIRouter(prefix="/api/datasets", tags=["数据管理"])


@router.get("")
def list_datasets(db: Session = Depends(get_db)):
    """获取数据集列表"""
    datasets = data_service.get_all_datasets(db)
    return [
        {
            "id": d.id,
            "name": d.name,
            "description": d.description,
            "num_variables": d.num_variables,
            "seq_length": d.seq_length,
            "data_type": d.data_type or "unknown",
            "is_builtin": d.is_builtin,
            "created_time": d.created_time.isoformat() if d.created_time else None,
        }
        for d in datasets
    ]


@router.get("/{dataset_id}")
def get_dataset(dataset_id: int, db: Session = Depends(get_db)):
    """获取数据集详情"""
    d = data_service.get_dataset_by_id(db, dataset_id)
    if not d:
        raise HTTPException(status_code=404, detail="数据集不存在")
    return {
        "id": d.id,
        "name": d.name,
        "description": d.description,
        "file_path": d.file_path,
        "num_variables": d.num_variables,
        "seq_length": d.seq_length,
        "is_builtin": d.is_builtin,
        "created_time": d.created_time.isoformat() if d.created_time else None,
    }


@router.get("/{dataset_id}/preview")
def preview_dataset(dataset_id: int, rows: int = 20, db: Session = Depends(get_db)):
    """数据预览"""
    result = data_service.get_dataset_preview(db, dataset_id, rows)
    if not result:
        raise HTTPException(status_code=404, detail="数据集不存在或文件不可读")
    return result


@router.get("/{dataset_id}/statistics")
def dataset_statistics(dataset_id: int, db: Session = Depends(get_db)):
    """数据统计信息"""
    result = data_service.get_dataset_statistics(db, dataset_id)
    if not result:
        raise HTTPException(status_code=404, detail="数据集不存在或文件不可读")
    return result


@router.post("/upload")
async def upload_dataset(
    name: str = Form(...),
    description: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """上传数据集（支持 CSV 和 NPY 格式）"""
    if not file.filename.endswith(('.csv', '.npy')):
        raise HTTPException(status_code=400, detail="仅支持 CSV 和 NPY 文件")
    content = await file.read()
    dataset, detected_type, warnings = data_service.upload_dataset(db, name, description, content, file.filename)
    return {
        "id": dataset.id,
        "name": dataset.name,
        "detected_type": detected_type,
        "num_variables": dataset.num_variables,
        "seq_length": dataset.seq_length,
        "warnings": warnings,
        "message": "上传成功",
    }


@router.delete("/{dataset_id}")
def delete_dataset(dataset_id: int, db: Session = Depends(get_db)):
    """删除数据集"""
    success = data_service.delete_dataset(db, dataset_id)
    if not success:
        raise HTTPException(status_code=404, detail="数据集不存在")
    return {"message": "删除成功"}
