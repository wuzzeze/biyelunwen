# compat/__init__.py
"""
macOS 兼容层 - 自动选择合适的 mamba-ssm 实现
"""
import sys
import platform
from pathlib import Path


def setup_mamba_compat():
    """
    设置 mamba-ssm 兼容层，优先使用 mamba-ssm-macos
    
    在 macOS Apple Silicon 上，将 mamba-ssm-macos 添加到 Python 路径的最前面，
    这样 import mamba_ssm 会优先使用 mamba-ssm-macos 的实现。
    
    Returns:
        bool: 是否启用了 macOS 兼容模式
    """
    is_macos_arm = sys.platform == "darwin" and platform.machine() == "arm64"
    
    if is_macos_arm:
        macos_mamba_path = Path(__file__).parent.parent / "mamba-ssm-macos"
        if macos_mamba_path.exists():
            sys.path.insert(0, str(macos_mamba_path))
            print(f"[SAMBA] 使用 mamba-ssm-macos 兼容层: {macos_mamba_path}")
            return True
        else:
            print(f"[SAMBA] 警告: mamba-ssm-macos 目录不存在: {macos_mamba_path}")
            return False
    else:
        print("[SAMBA] 使用原生 mamba-ssm")
        return False


IS_MACOS_COMPAT = setup_mamba_compat()
