"""数据库 ORM 模型定义"""
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text, JSON
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime

from backend.config import DATABASE_URL

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class Dataset(Base):
    """数据集表"""
    __tablename__ = "datasets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="数据集名称")
    description = Column(Text, comment="数据集描述")
    file_path = Column(String(500), nullable=False, comment="数据文件路径")
    num_variables = Column(Integer, comment="变量数量")
    seq_length = Column(Integer, comment="序列总长度")
    data_type = Column(String(20), default="unknown", comment="数据类型: forecast/anomaly/unknown")
    is_builtin = Column(Integer, default=0, comment="是否为内置数据集: 0-否, 1-是")
    created_time = Column(DateTime, default=datetime.now, comment="创建时间")

class ModelArchitecture(Base):
    """模型架构表"""
    __tablename__ = "model_architectures"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, unique=True, comment="架构名称")
    description = Column(Text, comment="架构描述")
    code_path = Column(String(500), comment="模型代码文件路径")
    param_info = Column(JSON, comment="参数说明 JSON")
    is_builtin = Column(Integer, default=0, comment="是否为内置架构: 0-否, 1-是")
    created_time = Column(DateTime, default=datetime.now, comment="创建时间")

class ModelInfo(Base):
    """模型权重表"""
    __tablename__ = "model_info"

    id = Column(Integer, primary_key=True, autoincrement=True)
    model_name = Column(String(100), nullable=False, comment="模型名称")
    model_type = Column(String(50), nullable=False, comment="模型类型: TSSM/FSSM_AD")
    architecture_id = Column(Integer, comment="关联的架构 ID")
    weight_path = Column(String(500), comment="模型权重文件路径")
    dataset_name = Column(String(100), comment="训练所用数据集名称")
    pred_len = Column(Integer, comment="预测长度")
    d_model = Column(Integer, comment="模型维度")
    e_layers = Column(Integer, comment="编码器层数")
    hyperparams = Column(JSON, comment="超参数 JSON")
    is_builtin = Column(Integer, default=0, comment="是否为内置模型: 0-否, 1-是")
    created_time = Column(DateTime, default=datetime.now, comment="创建时间")


class TrainTask(Base):
    """训练任务表"""
    __tablename__ = "train_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_name = Column(String(100), nullable=False, comment="任务名称")
    model_type = Column(String(50), nullable=False, comment="模型类型: TSSM/FSSM_AD")
    dataset_name = Column(String(100), nullable=False, comment="数据集名称")
    status = Column(String(20), default="pending", comment="任务状态: pending/running/completed/failed")
    hyperparams = Column(JSON, comment="超参数 JSON")
    train_log = Column(Text, comment="训练日志")
    best_metric = Column(JSON, comment="最优指标 JSON")
    model_id = Column(Integer, comment="训练产出的模型 ID")
    created_time = Column(DateTime, default=datetime.now, comment="创建时间")
    finished_time = Column(DateTime, comment="完成时间")


class PredictTask(Base):
    """预测任务表"""
    __tablename__ = "predict_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_name = Column(String(100), nullable=False, comment="任务名称")
    model_id = Column(Integer, nullable=False, comment="使用的模型 ID")
    dataset_name = Column(String(100), nullable=False, comment="预测数据集名称")
    pred_len = Column(Integer, nullable=False, comment="预测长度")
    status = Column(String(20), default="pending", comment="任务状态: pending/running/completed/failed")
    mse = Column(Float, comment="MSE 指标")
    mae = Column(Float, comment="MAE 指标")
    result_path = Column(String(500), comment="预测结果文件路径")
    created_time = Column(DateTime, default=datetime.now, comment="创建时间")
    finished_time = Column(DateTime, comment="完成时间")


class AnomalyTask(Base):
    """异常检测任务表"""
    __tablename__ = "anomaly_tasks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_name = Column(String(100), nullable=False, comment="任务名称")
    model_id = Column(Integer, comment="使用的模型 ID")
    dataset_name = Column(String(100), nullable=False, comment="检测数据集名称")
    status = Column(String(20), default="pending", comment="任务状态: pending/running/completed/failed")
    precision_score = Column(Float, comment="Precision")
    recall_score = Column(Float, comment="Recall")
    f1_score = Column(Float, comment="F1-Score")
    result_path = Column(String(500), comment="检测结果文件路径")
    created_time = Column(DateTime, default=datetime.now, comment="创建时间")
    finished_time = Column(DateTime, comment="完成时间")

def init_db():
    """初始化数据库，创建所有表"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """获取数据库会话"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
