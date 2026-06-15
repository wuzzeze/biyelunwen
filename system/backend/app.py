"""FastAPI 应用入口"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.database.models import init_db, SessionLocal
from backend.routes import dataset, model, model_arch, train, predict, anomaly, dashboard, compare
from backend.services.data_service import init_builtin_datasets
from backend.services.model_service import scan_checkpoints, init_builtin_architectures
from backend.services.mock_data import init_mock_tasks

app = FastAPI(
    title="多变量时间序列分析系统",
    description="基于 TSSM 和 FSSM-AD 模型的时间序列预测与异常检测平台",
    version="2.0.0",
)

# CORS 配置（允许前端跨域访问）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(dashboard.router)
app.include_router(dataset.router)
app.include_router(model.router)
app.include_router(model_arch.router)
app.include_router(train.router)
app.include_router(predict.router)
app.include_router(anomaly.router)
app.include_router(compare.router)


@app.on_event("startup")
def startup_event():
    """应用启动时初始化"""
    # 初始化数据库
    init_db()

    # 初始化内置数据
    db = SessionLocal()
    try:
        init_builtin_datasets(db)
        init_builtin_architectures(db)
        scan_checkpoints(db)
        init_mock_tasks(db)
    finally:
        db.close()


@app.get("/api/health")
def health_check():
    """健康检查"""
    return {"status": "ok", "message": "系统运行正常"}
