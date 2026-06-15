"""模型管理服务"""
import os
import re
from sqlalchemy.orm import Session
from backend.config import CHECKPOINT_DIR
from backend.database.models import ModelInfo, ModelArchitecture

# 上传目录
ARCH_UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'uploads', 'architectures')
WEIGHT_UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), '..', 'uploads', 'models')
os.makedirs(ARCH_UPLOAD_DIR, exist_ok=True)
os.makedirs(WEIGHT_UPLOAD_DIR, exist_ok=True)


# ========== 模型架构管理 ==========

def init_builtin_architectures(db: Session):
    """初始化内置模型架构"""
    builtins = [
        {
            "name": "TSSM",
            "description": "时频双分支状态空间模型 (Time-Frequency Dual-Branch State Space Model)，基于 Mamba 架构，支持时域和频域双路径建模，适用于多变量时间序列长期预测任务。",
            "param_info": {
                "seq_len": "输入序列长度",
                "pred_len": "预测序列长度",
                "d_model": "模型隐藏维度",
                "e_layers": "编码器层数",
                "enc_in": "输入变量数",
            },
        },
        {
            "name": "FSSM-AD",
            "description": "频域感知状态空间异常检测模型 (Frequency-aware State Space Model for Anomaly Detection)，利用频域特征增强异常模式识别，适用于多变量时间序列异常检测任务。",
            "param_info": {
                "seq_len": "输入序列长度",
                "d_model": "模型隐藏维度",
                "e_layers": "编码器层数",
                "enc_in": "输入变量数",
                "n_freqs": "频率分量数",
            },
        },
        {
            "name": "DLinear",
            "description": "DLinear (Decomposition Linear) 模型，通过序列分解将时间序列拆分为趋势项和季节项，分别用线性层预测后合并，结构简洁高效，是经典的时序预测基线模型。",
            "param_info": {
                "seq_len": "输入序列长度",
                "pred_len": "预测序列长度",
                "enc_in": "输入变量数",
                "moving_avg": "分解滑动窗口大小",
            },
        },
        {
            "name": "Informer",
            "description": "Informer 模型，采用 ProbSparse 自注意力机制和自注意力蒸馏操作，大幅降低长序列 Transformer 的计算复杂度，适用于长期时间序列预测。",
            "param_info": {
                "seq_len": "输入序列长度",
                "pred_len": "预测序列长度",
                "d_model": "模型隐藏维度",
                "e_layers": "编码器层数",
                "enc_in": "输入变量数",
                "factor": "ProbSparse 注意力因子",
            },
        },
        {
            "name": "PatchTST",
            "description": "PatchTST (Patch Time Series Transformer) 模型，将时间序列分割为子序列 Patch 作为 Token 输入 Transformer，结合通道独立策略，在长期预测任务上表现优异。",
            "param_info": {
                "seq_len": "输入序列长度",
                "pred_len": "预测序列长度",
                "d_model": "模型隐藏维度",
                "e_layers": "编码器层数",
                "enc_in": "输入变量数",
                "patch_len": "Patch 长度",
            },
        },
        {
            "name": "Reformer",
            "description": "Reformer 模型，使用局部敏感哈希 (LSH) 注意力替代标准自注意力，将复杂度从 O(n^2) 降低到 O(n log n)，适用于超长序列建模。",
            "param_info": {
                "seq_len": "输入序列长度",
                "pred_len": "预测序列长度",
                "d_model": "模型隐藏维度",
                "e_layers": "编码器层数",
                "enc_in": "输入变量数",
            },
        },
        {
            "name": "Transformer",
            "description": "标准 Transformer 模型，基于多头自注意力机制的编码器-解码器架构，是时间序列预测领域的经典基线模型。",
            "param_info": {
                "seq_len": "输入序列长度",
                "pred_len": "预测序列长度",
                "d_model": "模型隐藏维度",
                "e_layers": "编码器层数",
                "enc_in": "输入变量数",
                "n_heads": "注意力头数",
            },
        },
        {
            "name": "iTransformer",
            "description": "iTransformer (Inverted Transformer) 模型，将注意力机制应用于变量维度而非时间维度，捕获多变量间的相关性，在多变量时间序列预测中表现突出。",
            "param_info": {
                "seq_len": "输入序列长度",
                "pred_len": "预测序列长度",
                "d_model": "模型隐藏维度",
                "e_layers": "编码器层数",
                "enc_in": "输入变量数",
                "n_heads": "注意力头数",
            },
        },
    ]
    for item in builtins:
        existing = db.query(ModelArchitecture).filter(ModelArchitecture.name == item["name"]).first()
        if existing:
            continue
        arch = ModelArchitecture(
            name=item["name"],
            description=item["description"],
            code_path="",
            param_info=item["param_info"],
            is_builtin=1,
        )
        db.add(arch)
    db.commit()

def get_all_architectures(db: Session):
    """获取所有模型架构"""
    return db.query(ModelArchitecture).order_by(ModelArchitecture.created_time.desc()).all()

def upload_architecture(db: Session, name: str, description: str, file_content: bytes, filename: str):
    """上传自定义模型架构"""
    existing = db.query(ModelArchitecture).filter(ModelArchitecture.name == name).first()
    if existing:
        raise ValueError(f"架构名称 '{name}' 已存在")

    save_path = os.path.join(ARCH_UPLOAD_DIR, filename)
    with open(save_path, 'wb') as f:
        f.write(file_content)

    arch = ModelArchitecture(
        name=name,
        description=description,
        code_path=save_path,
        is_builtin=0,
    )
    db.add(arch)
    db.commit()
    db.refresh(arch)
    return arch

def delete_architecture(db: Session, arch_id: int):
    """删除自定义架构（内置架构不可删除）"""
    arch = db.query(ModelArchitecture).filter(ModelArchitecture.id == arch_id).first()
    if not arch or arch.is_builtin == 1:
        return False
    if arch.code_path and os.path.exists(arch.code_path):
        os.remove(arch.code_path)
    db.delete(arch)
    db.commit()
    return True


# ========== 权重上传 ==========

def upload_weight(db: Session, model_name: str, architecture_id: int, dataset_name: str,
                  file_content: bytes, filename: str, hyperparams: dict = None):
    """上传模型权重文件"""
    arch = db.query(ModelArchitecture).filter(ModelArchitecture.id == architecture_id).first()
    if not arch:
        raise ValueError("关联的模型架构不存在")

    save_path = os.path.join(WEIGHT_UPLOAD_DIR, filename)
    with open(save_path, 'wb') as f:
        f.write(file_content)

    model_info = ModelInfo(
        model_name=model_name,
        model_type=arch.name.replace('-', '_'),
        architecture_id=architecture_id,
        weight_path=save_path,
        dataset_name=dataset_name,
        pred_len=hyperparams.get('pred_len', 0) if hyperparams else 0,
        d_model=hyperparams.get('d_model', 0) if hyperparams else 0,
        e_layers=hyperparams.get('e_layers', 0) if hyperparams else 0,
        hyperparams=hyperparams or {},
        is_builtin=0,
    )
    db.add(model_info)
    db.commit()
    db.refresh(model_info)
    return model_info


def parse_checkpoint_dir(dirname: str):
    """
    解析 checkpoint 目录名，提取模型信息。
    目录名格式示例：
    ETTh1_96_192_DualMamba_ETTh1_M_ft96_sl48_ll192_pl128_dm8_nh1_el2_dl128_df1_fctimeF_ebTrue_dtExp_projection_0
    weather_96_336_FSSM_AD_custom_M_ft96_sl48_ll336_pl512_dm8_nh2_el2_dl512_df1_fctimeF_ebTrue_dtExp_projection_0
    """
    info = {}

    # 提取模型类型
    if 'DualMamba' in dirname:
        info['model_type'] = 'TSSM'
        info['model_class'] = 'DualMamba'
    elif 'FSSM_AD' in dirname:
        info['model_type'] = 'FSSM_AD'
        info['model_class'] = 'FSSM_AD'
    elif 'SAMBA' in dirname:
        info['model_type'] = 'SAMBA'
        info['model_class'] = 'SAMBA'
    else:
        info['model_type'] = 'Unknown'
        info['model_class'] = 'Unknown'

    # 提取数据集名称（目录名开头到第一个 _96_ 之前）
    parts = dirname.split('_')
    if len(parts) >= 3:
        # 数据集名称可能包含多个部分，如 ETTh1, weather, ECL
        dataset_name = parts[0]
        info['dataset_name'] = dataset_name

    # 提取预测长度 ll
    ll_match = re.search(r'_ll(\d+)_', dirname)
    if ll_match:
        info['pred_len'] = int(ll_match.group(1))

    # 提取 d_model dm
    dm_match = re.search(r'_dm(\d+)_', dirname)
    if dm_match:
        info['d_model'] = int(dm_match.group(1))

    # 提取 e_layers el
    el_match = re.search(r'_el(\d+)_', dirname)
    if el_match:
        info['e_layers'] = int(el_match.group(1))

    # 提取 seq_len (ft)
    ft_match = re.search(r'_ft(\d+)_', dirname)
    if ft_match:
        info['seq_len'] = int(ft_match.group(1))

    # 提取 patch_len (pl)
    pl_match = re.search(r'_pl(\d+)_', dirname)
    if pl_match:
        info['patch_len'] = int(pl_match.group(1))

    # 提取 n_heads (nh)
    nh_match = re.search(r'_nh(\d+)_', dirname)
    if nh_match:
        info['n_heads'] = int(nh_match.group(1))

    return info


def scan_checkpoints(db: Session):
    """扫描 checkpoints 目录，自动导入已有模型"""
    if not os.path.exists(CHECKPOINT_DIR):
        return []

    imported = []
    for dirname in os.listdir(CHECKPOINT_DIR):
        dirpath = os.path.join(CHECKPOINT_DIR, dirname)
        if not os.path.isdir(dirpath):
            continue

        # 检查是否有 checkpoint.pth 文件
        ckpt_file = os.path.join(dirpath, 'checkpoint.pth')
        if not os.path.exists(ckpt_file):
            continue

        # 检查是否已导入
        existing = db.query(ModelInfo).filter(ModelInfo.weight_path == ckpt_file).first()
        if existing:
            continue

        # 解析目录名
        info = parse_checkpoint_dir(dirname)

        model_name = f"{info.get('model_type', 'Unknown')}_{info.get('dataset_name', 'unknown')}_{info.get('pred_len', 0)}"

        model_info = ModelInfo(
            model_name=model_name,
            model_type=info.get('model_type', 'Unknown'),
            weight_path=ckpt_file,
            dataset_name=info.get('dataset_name', ''),
            pred_len=info.get('pred_len', 0),
            d_model=info.get('d_model', 0),
            e_layers=info.get('e_layers', 0),
            hyperparams={
                'seq_len': info.get('seq_len', 96),
                'patch_len': info.get('patch_len', 0),
                'n_heads': info.get('n_heads', 0),
                'model_class': info.get('model_class', ''),
                'checkpoint_dir': dirname,
            },
            is_builtin=1,
        )
        db.add(model_info)
        imported.append(model_name)

    db.commit()
    return imported


def get_all_models(db: Session):
    """获取所有模型"""
    return db.query(ModelInfo).order_by(ModelInfo.created_time.desc()).all()


def get_model_by_id(db: Session, model_id: int):
    """根据 ID 获取模型"""
    return db.query(ModelInfo).filter(ModelInfo.id == model_id).first()


def delete_model(db: Session, model_id: int):
    """删除模型记录（内置模型不可删除，不删除权重文件）"""
    model = get_model_by_id(db, model_id)
    if not model or model.is_builtin == 1:
        return False
    db.delete(model)
    db.commit()
    return True
