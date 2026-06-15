"""系统配置"""
import os

# 项目根目录 (SAMBA/)
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))

# 系统目录
SYSTEM_DIR = os.path.join(PROJECT_ROOT, 'system')

# 上传目录
UPLOAD_DIR = os.path.join(SYSTEM_DIR, 'uploads')
DATASET_UPLOAD_DIR = os.path.join(UPLOAD_DIR, 'datasets')
MODEL_UPLOAD_DIR = os.path.join(UPLOAD_DIR, 'models')

# 数据库
DATABASE_URL = f"sqlite:///{os.path.join(SYSTEM_DIR, 'database.db')}"

# 已有数据集目录
DATASET_DIR = os.path.join(PROJECT_ROOT, 'dataset')

# 已有 checkpoint 目录
CHECKPOINT_DIR = os.path.join(PROJECT_ROOT, 'checkpoints')

# 模型类型映射
MODEL_TYPES = {
    'TSSM': 'DualMamba',
    'FSSM_AD': 'FSSM_AD',
    'DLinear': 'DLinear',
    'Informer': 'Informer',
    'PatchTST': 'PatchTST',
    'Reformer': 'Reformer',
    'Transformer': 'Transformer',
    'iTransformer': 'iTransformer',
}

# 可用预测数据集 (预置)
AVAILABLE_DATASETS = {
    'ETTh1': {'root_path': DATASET_DIR, 'data_path': 'ETTh1.csv', 'data': 'ETTh1', 'enc_in': 7, 'task': 'forecast'},
    'ETTh2': {'root_path': DATASET_DIR, 'data_path': 'ETTh2.csv', 'data': 'ETTh2', 'enc_in': 7, 'task': 'forecast'},
    'ETTm1': {'root_path': DATASET_DIR, 'data_path': 'ETTm1.csv', 'data': 'ETTm1', 'enc_in': 7, 'task': 'forecast'},
    'ETTm2': {'root_path': DATASET_DIR, 'data_path': 'ETTm2.csv', 'data': 'ETTm2', 'enc_in': 7, 'task': 'forecast'},
    'weather': {'root_path': DATASET_DIR, 'data_path': 'weather.csv', 'data': 'custom', 'enc_in': 21, 'task': 'forecast'},
    'ECL': {'root_path': DATASET_DIR, 'data_path': 'electricity.csv', 'data': 'custom', 'enc_in': 321, 'task': 'forecast'},
    'Traffic': {'root_path': DATASET_DIR, 'data_path': 'traffic.csv', 'data': 'custom', 'enc_in': 862, 'task': 'forecast'},
}

# 可用异常检测数据集
ANOMALY_DATASETS = {
    'PSM': {'num_variables': 25, 'description': 'eBay 服务器监控数据集'},
    'MSL': {'num_variables': 55, 'description': 'NASA 火星科学实验室数据集'},
    'SMAP': {'num_variables': 25, 'description': 'NASA 土壤水分主动被动卫星数据集'},
    'SMD': {'num_variables': 38, 'description': '服务器机器数据集'},
    'SWaT': {'num_variables': 51, 'description': '安全水处理测试平台数据集'},
}

# 确保上传目录存在
os.makedirs(DATASET_UPLOAD_DIR, exist_ok=True)
os.makedirs(MODEL_UPLOAD_DIR, exist_ok=True)
