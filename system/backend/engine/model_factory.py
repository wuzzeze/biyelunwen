"""模型工厂 - 统一的模型创建和加载接口"""
import os
import sys
import torch
from types import SimpleNamespace

# 将项目根目录加入 sys.path，以便导入 model/ 和 layers/
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

# 初始化 macOS 兼容层
from compat import setup_mamba_compat
setup_mamba_compat()


def create_model(model_type: str, configs: dict):
    """
    根据模型类型创建模型实例。

    Args:
        model_type: 模型类型，'TSSM' 或 'FSSM_AD'
        configs: 模型配置字典

    Returns:
        nn.Module 模型实例
    """
    # 构造 configs 命名空间（模拟 argparse.Namespace）
    default_configs = {
        'seq_len': 96,
        'pred_len': 96,
        'enc_in': 7,
        'dec_in': 7,
        'c_out': 7,
        'd_model': 512,
        'n_heads': 8,
        'e_layers': 2,
        'd_layers': 1,
        'd_ff': 128,
        'moving_avg': 25,
        'factor': 1,
        'dropout': 0.1,
        'embed': 'timeF',
        'activation': 'gelu',
        'output_attention': False,
        'distil': True,
        'patch_len': 16,
        'stride': 8,
        'label_len': 48,
    }
    default_configs.update(configs)

    # 确保 dec_in 和 c_out 与 enc_in 一致
    default_configs['dec_in'] = default_configs.get('enc_in', 7)
    default_configs['c_out'] = default_configs.get('enc_in', 7)
    default_configs['label_len'] = default_configs.get('seq_len', 96) // 2

    cfg = SimpleNamespace(**default_configs)

    if model_type == 'TSSM':
        from model.DualMamba import Model
    elif model_type == 'FSSM_AD':
        from model.FSSM_AD import Model
    elif model_type == 'SAMBA':
        from model.SAMBA import Model
    elif model_type == 'DLinear':
        from model.DLinear import Model
    elif model_type == 'Informer':
        from model.Informer import Model
    elif model_type == 'PatchTST':
        from model.PatchTST import Model
    elif model_type == 'Reformer':
        from model.Reformer import Model
    elif model_type == 'Transformer':
        from model.Transformer import Model
    elif model_type == 'iTransformer':
        from model.iTransformer import Model
    else:
        raise ValueError(f"不支持的模型类型: {model_type}")

    model = Model(cfg)
    return model


def load_checkpoint(model, checkpoint_path: str):
    """
    加载模型权重。

    Args:
        model: nn.Module 模型实例
        checkpoint_path: checkpoint 文件路径
    """
    if not os.path.exists(checkpoint_path):
        raise FileNotFoundError(f"Checkpoint 文件不存在: {checkpoint_path}")

    device = torch.device('mps' if torch.backends.mps.is_available() else 'cpu')
    state_dict = torch.load(checkpoint_path, map_location=device)
    model.load_state_dict(state_dict, strict=False)
    return model
