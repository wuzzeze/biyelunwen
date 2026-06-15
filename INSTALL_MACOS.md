# Mac M2 安装和使用指南

本指南介绍如何在 Mac M2 (Apple Silicon) 上安装和运行 SAMBA 项目。

## 系统要求

- **操作系统**: macOS 12.3+
- **硬件**: Apple Silicon (M1/M2/M3/M4)
- **Python**: 3.10
- **包管理器**: uv

## 安装步骤

### 1. 创建虚拟环境并安装依赖

```bash
# 进入项目目录
cd SAMBA

# 使用 uv 创建 Python 3.10 虚拟环境并安装依赖
uv venv --python 3.10
source .venv/bin/activate

# 安装项目依赖
uv pip install -e .

# 安装 mamba-ssm-macos 的依赖
cd mamba-ssm-macos
uv pip install -r requirements.txt
cd ..
```

### 2. 验证安装

```bash
# 检查 MPS 是否可用
python -c "import torch; print('MPS Available:', torch.backends.mps.is_available())"

# 检查 mamba_ssm 导入
python -c "from compat import setup_mamba_compat; setup_mamba_compat(); from mamba_ssm import selective_scan_fn; print('Import successful!')"
```

## 运行训练

```bash
# 激活虚拟环境
source .venv/bin/activate

# 运行 SAMBA 模型训练（以 weather 数据集为例）
bash ./scripts/SAMBA/weather.sh
```

## 项目改造说明

本项目已针对 macOS Apple Silicon 进行了以下改造：

### 1. 兼容层 (`compat/`)
- `__init__.py`: 自动检测 macOS Apple Silicon 并加载 mamba-ssm-macos
- `device.py`: 设备选择工具，支持 CUDA、MPS、CPU

### 2. Fallback 实现
- `layers/samba_simple.py`: 添加了 `causal_conv1d` 的纯 PyTorch fallback
- `layers/mixer_seq_simple.py`: 添加了 `RMSNorm` 的纯 PyTorch fallback

### 3. MPS 支持
- `experiments/exp_basic.py`: 设备获取逻辑支持 MPS
- `run.py`: 初始化兼容层，支持 MPS 加速

## 性能说明

| 特性 | CUDA (NVIDIA) | MPS (Apple Silicon) |
|------|---------------|---------------------|
| 支持设备 | NVIDIA GPU | M1/M2/M3/M4 |
| 性能 | 最优 | 良好（约 CUDA 的 60-80%） |
| 内存 | 独立显存 | 统一内存 |

### 性能优化建议

1. **减小 batch size**: MPS 使用统一内存，大模型可能需要减小 batch size
2. **内存管理**: 已在 `run.py` 中设置 `PYTORCH_MPS_HIGH_WATERMARK_RATIO=0.0`

## 常见问题

### Q1: MPS 不可用
```bash
# 检查 PyTorch 版本（需要 2.0+）
python -c "import torch; print(torch.__version__)"

# 检查 macOS 版本（需要 12.3+）
sw_vers
```

### Q2: 导入 mamba_ssm 失败
确保已正确克隆 mamba-ssm-macos 到项目根目录：
```bash
ls mamba-ssm-macos/mamba_ssm
```

### Q3: 训练速度慢
- 减小 batch size
- 关闭其他占用 GPU 的应用
- 确保使用 MPS 而非 CPU

## 文件结构

```
SAMBA/
├── compat/                      # macOS 兼容层
│   ├── __init__.py              # 兼容初始化
│   └── device.py                # 设备选择工具
├── mamba-ssm-macos/             # macOS 兼容的 mamba-ssm
├── layers/
│   ├── samba_simple.py          # 添加了 fallback
│   └── mixer_seq_simple.py      # 添加了 fallback
├── experiments/
│   └── exp_basic.py             # 支持 MPS
├── run.py                       # 初始化兼容层
├── pyproject.toml               # uv 依赖配置
└── INSTALL_MACOS.md             # 本文档
```
