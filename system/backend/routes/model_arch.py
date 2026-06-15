"""模型架构管理 API 路由"""
import os
from fastapi import APIRouter, Depends, UploadFile, File, Form, HTTPException
from sqlalchemy.orm import Session
from backend.database.models import get_db
from backend.services import model_service

router = APIRouter(prefix="/api/architectures", tags=["模型架构管理"])

@router.get("")
def list_architectures(db: Session = Depends(get_db)):
    """获取所有模型架构列表"""
    archs = model_service.get_all_architectures(db)
    return [
        {
            "id": a.id,
            "name": a.name,
            "description": a.description,
            "code_path": a.code_path,
            "param_info": a.param_info,
            "is_builtin": a.is_builtin,
            "created_time": a.created_time.isoformat() if a.created_time else None,
        }
        for a in archs
    ]

@router.post("/upload")
async def upload_architecture(
    name: str = Form(...),
    description: str = Form(""),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """上传自定义模型架构代码（.py 文件）"""
    if not file.filename.endswith('.py'):
        raise HTTPException(status_code=400, detail="仅支持 .py 文件")
    content = await file.read()
    try:
        arch = model_service.upload_architecture(db, name, description, content, file.filename)
        return {
            "id": arch.id,
            "name": arch.name,
            "message": "模型架构上传成功",
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

@router.delete("/{arch_id}")
def delete_architecture(arch_id: int, db: Session = Depends(get_db)):
    """删除自定义模型架构"""
    success = model_service.delete_architecture(db, arch_id)
    if not success:
        raise HTTPException(status_code=404, detail="架构不存在或为内置架构不可删除")
    return {"message": "删除成功"}
