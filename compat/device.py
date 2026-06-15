# compat/device.py
"""
设备选择工具 - 支持 CUDA、MPS、CPU
"""
import torch


def get_device(prefer_gpu=True):
    """
    获取最佳可用设备
    
    优先级：CUDA > MPS > CPU
    
    Args:
        prefer_gpu: 是否优先使用 GPU
    
    Returns:
        torch.device: 可用的设备
    """
    if prefer_gpu:
        if torch.cuda.is_available():
            return torch.device('cuda')
        elif torch.backends.mps.is_available():
            return torch.device('mps')
    return torch.device('cpu')


def get_device_info():
    """
    获取设备信息
    
    Returns:
        dict: 包含设备可用性和当前设备的信息
    """
    info = {
        'cuda_available': torch.cuda.is_available(),
        'mps_available': torch.backends.mps.is_available(),
        'device': str(get_device()),
    }
    if torch.cuda.is_available():
        info['cuda_device_name'] = torch.cuda.get_device_name(0)
    return info


if __name__ == "__main__":
    print(get_device_info())
