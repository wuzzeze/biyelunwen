### AdaNSMamba模型实现 ###
实现 AdaNSMamba（Adaptive Non-Stationary Mamba）模型，缝合 FredNormer 的频域自适应归一化和 ChannelNormalization 的通道感知参数，基于 Mamba 骨干构建端到端的非平稳时间序列预测模型，并无缝集成到现有 SAMBA 项目实验体系中。

# 基于频域通道自适应归一化的非平稳 Mamba 预测模型（AdaNSMamba）实现计划

## 背景与目标

设计并实现 AdaNSMamba 模型，缝合两篇论文的核心模块：
- **FredNormer**（arXiv 2410.01860）：频率稳定性度量 + 可学习加权层，实现频域自适应归一化
- **ChannelNormalization**（ICML 2025）：通道特定仿射参数 + 通道相似度自适应加权

模型需无缝集成到现有 SAMBA 项目实验体系，不改变数据集处理、实验流程和脚本结构。

> [!IMPORTANT]
> 所有修改仅限于新增文件和 `exp_basic.py` 的模型注册，严禁修改现有模型代码、数据加载器或实验流程。

## Proposed Changes

### 核心模块层（layers/）

#### [NEW] [adansmamba_modules.py](file:///Users/wuziao/PycharmProjects/SAMBA/layers/adansmamba_modules.py)

包含 AdaNSMamba 的两个核心模块：

**模块 1：FrequencyStabilityNorm（频域自适应归一化）**
- 借鉴 FredNormer 的 Algorithm 1 和 Algorithm 2
- 训练前统计频率稳定性度量 S(k) = μ(A(k)) / σ(A(k))
- 可学习线性投影层分别处理实部和虚部：F'_r = F_r ⊙ (S × W_r + B_r)
- 1D-差分预处理 + DFT → 加权 → IDFT 的完整流程
- 输入输出 shape：[B, L, N] → [B, L, N]

**模块 2：ChannelAdaptiveAffine（通道自适应仿射变换）**
- 借鉴 CN 的通道特定参数 α_c, β_c
- 借鉴 ACN 的余弦相似度注意力机制动态调整参数
- 替换 Mamba 层中的 LayerNorm
- 输入输出 shape：[B, N, D] → [B, N, D]

核心代码参考：
- FredNormer 算法：`papers/FredNormer.pdf` 中的 Algorithm 1（频率稳定性度量）和 Algorithm 2（频率稳定性加权）
- CN/ACN 实现：`CN/layers/Mamba_EncDec_CN.py` 中的 `ChannelwiseLayerNorm` 和 `CN/layers/Mamba_EncDec_ACN.py` 中的 `CosineSimilarityWeightedAverage`

---

### 模型层（model/）

#### [NEW] [AdaNSMamba.py](file:///Users/wuziao/PycharmProjects/SAMBA/model/AdaNSMamba.py)

AdaNSMamba 主模型文件，遵循项目模型接口规范：

```python
class Model(nn.Module):
    def __init__(self, configs):
        # configs.seq_len, configs.pred_len, configs.enc_in, configs.d_model 等
    
    def forward(self, x_enc, x_mark_enc, x_dec, x_mark_dec, mask=None):
        # 输入: x_enc [B, L, N]
        # 输出: [B, pred_len, N]
```

**模型架构流程**：
1. FrequencyStabilityNorm 归一化（频域自适应 + 通道感知）
2. Patch Embedding + Positional Encoding
3. Mamba Layers（复用 `layers/mixer_seq_simple.py` 中的 `create_block`）
4. ChannelAdaptiveAffine 替换 Mamba 内部的 LayerNorm
5. FlattenHead 预测
6. 频域反归一化

**关键设计决策**：
- 复用 `layers/mixer_seq_simple.py` 的 Mamba 实现（与 TSSM 共享骨干）
- 复用 `layers/Embed.py` 的 PatchEmbedding（与 TSSM 共享嵌入层）
- FrequencyStabilityNorm 的统计量 S 在第一个 epoch 的第一个 batch 中计算并缓存
- 超参数通过 `getattr(configs, 'param_name', default)` 获取，无需修改 argparse

---

### 模型注册

#### [MODIFY] [exp_basic.py](file:///Users/wuziao/PycharmProjects/SAMBA/experiments/exp_basic.py)

在 `model_dict` 中添加 AdaNSMamba 的注册：

```diff
+ from model.AdaNSMamba import Model as AdaNSMamba

  self.model_dict = {
      # ... 现有模型
+     'AdaNSMamba': AdaNSMamba,
  }
```

---

### 实验脚本

#### [NEW] [scripts/AdaNSMamba/](file:///Users/wuziao/PycharmProjects/SAMBA/scripts/AdaNSMamba/)

创建与 DualMamba 完全一致的实验脚本目录，包含以下脚本：

- `ETTh1.sh` - ETTh1 数据集实验
- `ETTh2.sh` - ETTh2 数据集实验
- `ETTm1.sh` - ETTm1 数据集实验
- `ETTm2.sh` - ETTm2 数据集实验
- `weather.sh` - Weather 数据集实验
- `ECL.sh` - Electricity 数据集实验
- `traffic.sh` - Traffic 数据集实验（如果 DualMamba 有的话）

脚本参数与 DualMamba 保持一致，仅修改 `model_name=AdaNSMamba`。

---

### 设计文档

#### [NEW] [AdaNSMamba_Design_Document.md](file:///Users/wuziao/PycharmProjects/SAMBA/AdaNSMamba_Design_Document.md)

记录模型设计文档，包含：
- 模型架构图
- 核心公式
- 缝合论文对照表
- 与 TSSM 的差异化分析
- 超参数说明

---

## Verification Plan

### Automated Tests

1. **模型实例化测试**：
```bash
python -c "
from model.AdaNSMamba import Model
import argparse
args = argparse.Namespace(seq_len=96, pred_len=96, enc_in=7, d_model=512, 
                          e_layers=2, d_layers=0, d_ff=512, dropout=0.1)
model = Model(args)
import torch
x = torch.randn(2, 96, 7)
out = model(x, None, None, None)
print(f'Input: {x.shape}, Output: {out.shape}')
assert out.shape == (2, 96, 7), f'Expected (2, 96, 7), got {out.shape}'
print('PASSED')
"
```

2. **FrequencyStabilityNorm 单元测试**：
```bash
python -c "
from layers.adansmamba_modules import FrequencyStabilityNorm
import torch
fsn = FrequencyStabilityNorm(seq_len=96, n_channels=7)
x = torch.randn(32, 96, 7)
# 模拟统计量计算
fsn.compute_stability(x)
out = fsn(x)
assert out.shape == x.shape
print('FrequencyStabilityNorm PASSED')
"
```

3. **完整训练流程测试**（使用最小配置）：
```bash
python -u run.py \
  --is_training 1 \
  --model AdaNSMamba \
  --data ETTh1 \
  --root_path ./dataset/ \
  --data_path ETTh1.csv \
  --seq_len 96 --pred_len 96 \
  --e_layers 1 --d_model 128 \
  --train_epochs 1 --batch_size 4 \
  --itr 1
```

### Manual Verification

- 用户运行完整实验脚本，对比 AdaNSMamba 与 DualMamba 的 MSE/MAE
- 用户检查模型参数量和训练速度是否合理
- 用户验证消融实验：w/o FrequencyStabilityNorm、w/o ChannelAdaptiveAffine

updateAtTime: 2026/3/20 12:04:30

planId: a5d8e79b-1c0a-4b07-b2ff-4a3d996aafe7