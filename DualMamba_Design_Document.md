# DualMamba: A Unified State Space Model for Multi-Dependency Time Series Forecasting

## 📋 项目概述

DualMamba 是一个基于状态空间模型 (State Space Model, SSM) 的多变量长期时间序列预测模型。它采用**双路径架构**，同时建模时间维度的顺序依赖和变量维度的跨变量依赖。

### 核心创新点

1. **双路径架构**：分离处理时间依赖和变量依赖
2. **时间分解编码器 (TDE)**：结合序列分解和 Mamba 建模时间模式
3. **频谱相似度编码器 (SSE)**：利用 FFT 和马氏距离发现变量间的相似性
4. **Gumbel-Softmax 软聚合**：可微分的稀疏变量聚合机制

---

## 🏗️ 模型架构

```
输入: x ∈ R^{B × L × N}  (Batch × SeqLen × NumVariables)
                    │
                    ▼
            ┌───────────────┐
            │   RevIN 归一化  │
            └───────────────┘
                    │
        ┌───────────┴───────────┐
        ▼                       ▼
┌───────────────┐       ┌───────────────┐
│      TDE      │       │      SSE      │
│ (时间分解编码器) │       │ (频谱相似度编码器) │
└───────────────┘       └───────────────┘
        │                       │
        └───────────┬───────────┘
                    ▼
            ┌───────────────┐
            │   特征融合层   │
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │    预测头     │
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  RevIN 反归一化 │
            └───────────────┘
                    │
                    ▼
输出: y ∈ R^{B × pred_len × N}
```

---

## 📦 模块详解

### 1. TDE (Temporal Decomposition Encoder) - 时间分解编码器

**目的**：捕捉时间序列中的顺序依赖和语义依赖

**组成**：
- **Series Decomposition**：将序列分解为趋势和季节性成分
- **Patch Embedding**：将长序列切分为 patch 并投影到高维空间
- **Mamba Layers**：使用 SSM 建模时间依赖

```python
class SeriesDecomposition(nn.Module):
    """
    序列分解模块
    Trend = MovingAverage(x)
    Seasonal = x - Trend
    """
    def __init__(self, kernel_size=25):
        self.moving_avg = MovingAverage(kernel_size, stride=1)

    def forward(self, x):
        # x: [B, L, N]
        trend = self.moving_avg(x)
        seasonal = x - trend
        return trend, seasonal
```

**数据流**：
```
x [B, L, N] 
    → Series Decomposition → seasonal [B, L, N]
    → Permute → [B, N, L]
    → Padding + Unfold → [B, N, num_patches, patch_len]
    → Linear Projection → [B, N, num_patches, d_model]
    → Reshape → [B*N, num_patches, d_model]
    → Mamba Layers → [B*N, num_patches, d_model]
    → Reshape → [B, N, num_patches, d_model]
```

### 2. SSE (Spectral Similarity Encoder) - 频谱相似度编码器

**目的**：发现变量间的相似性并进行跨变量信息聚合

**组成**：
- **Spectral Similarity**：FFT + 马氏距离计算变量相似度
- **Soft Aggregation**：Gumbel-Softmax 软聚合
- **Mamba Layers**：沿变量维度建模依赖

```python
class SpectralSimilarity(nn.Module):
    """
    频谱相似度模块
    1. FFT 变换到频域
    2. 计算成对马氏距离
    3. Softmax 转换为相似度
    """
    def __init__(self, seq_len):
        self.freq_dim = seq_len // 2 + 1
        self.A = nn.Parameter(torch.randn(self.freq_dim, self.freq_dim) * 0.01)
        
    def forward(self, x):
        # x: [B, N, L]
        # FFT (注意：MPS 不支持，需在 CPU 执行)
        device = x.device
        x_freq = torch.abs(torch.fft.rfft(x.cpu(), dim=-1)).to(device)
        
        # 计算成对差异
        x1 = x_freq.unsqueeze(2)  # [B, N, 1, freq_dim]
        x2 = x_freq.unsqueeze(1)  # [B, 1, N, freq_dim]
        diff = x1 - x2  # [B, N, N, freq_dim]
        
        # 马氏距离
        temp = torch.einsum("dk,bijk->bijd", self.A, diff)
        dist = torch.einsum("bijd,bijd->bij", temp, temp)
        
        # 距离转相似度 (使用 softmax 更稳定)
        similarity = F.softmax(-dist, dim=-1)
        return similarity
```

```python
class SoftAggregation(nn.Module):
    """
    软聚合模块
    x_agg[i] = Σ_j (similarity[i,j] × x[j])
    x_out = x + α × x_agg
    """
    def __init__(self, tau=0.5):
        self.gumbel_sampler = GumbelSoftmaxSampler(tau=tau)
        self.alpha = nn.Parameter(torch.tensor(0.1))
        
    def forward(self, x, similarity):
        soft_mask = self.gumbel_sampler(similarity)
        x_agg = torch.einsum("bnm,bml->bnl", soft_mask, x)
        x_out = x + self.alpha * x_agg
        return x_out
```

**数据流**：
```
x [B, L, N] 
    → Permute → [B, N, L]
    → SpectralSimilarity → similarity [B, N, N]
    → SoftAggregation → x_enhanced [B, N, L]
    → Padding + Unfold → [B, N, num_patches, patch_len]
    → Linear Projection → [B, N, num_patches, d_model]
    → Reshape → [B*num_patches, N, d_model]  # 注意：沿变量维度
    → Mamba Layers → [B*num_patches, N, d_model]
    → Reshape → [B, N, num_patches, d_model]
```

### 3. 特征融合层

```python
# 拼接两路特征
enc_out = torch.cat((enc_out_time, enc_out_var), dim=-1)  # [B, N, num_patches, d_model*2]

# 融合
self.ff = nn.Sequential(
    nn.Linear(d_model * 2, d_model),
    nn.GELU(),
    nn.Dropout(dropout),
    nn.Linear(d_model, d_model)
)
enc_out = self.ff(enc_out)  # [B, N, num_patches, d_model]
```

### 4. 预测头

```python
class FlattenHead(nn.Module):
    """
    将编码器输出展平并投影到预测长度
    """
    def __init__(self, n_vars, nf, target_window):
        self.flatten = nn.Flatten(start_dim=-2)
        self.linear = nn.Linear(nf, target_window)
        self.dropout = nn.Dropout(0.1)
            
    def forward(self, x):
        # x: [B, N, d_model, num_patches]
        x = self.flatten(x)  # [B, N, d_model * num_patches]
        x = self.linear(x)   # [B, N, target_window]
        x = self.dropout(x)
        return x
```

---

## ⚙️ 配置参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `seq_len` | int | 96 | 输入序列长度 |
| `pred_len` | int | 96 | 预测长度 |
| `patch_len` | int | 16 | Patch 长度 |
| `stride` | int | 8 | Patch 步长 |
| `d_model` | int | 512 | 模型维度 |
| `d_state1` | int | 16 | TDE 的 SSM 状态维度 |
| `d_state2` | int | 16 | SSE 的 SSM 状态维度 |
| `d_ff` | int | 512 | FFN 中间维度 |
| `e_layers` | int | 1-2 | TDE Mamba 层数 |
| `d_layers` | int | 1-2 | SSE Mamba 层数 |
| `enc_in` | int | - | 输入变量数 |
| `dropout` | float | 0.1 | Dropout 率 |
| `decomp_kernel` | int | 25 | 序列分解的滑动平均核大小 |
| `gumbel_tau` | float | 0.5 | Gumbel-Softmax 温度参数 |

---

## 🍎 macOS Apple Silicon 适配注意事项

### MPS 不支持的操作

以下操作在 MPS 上不支持，需要特殊处理：

1. **FFT 操作** (`torch.fft.rfft`)
   ```python
   # 解决方案：在 CPU 上执行
   device = x.device
   x_freq = torch.abs(torch.fft.rfft(x.cpu(), dim=-1)).to(device)
   ```

2. **unfold_backward** (反向传播)
   ```python
   # 解决方案：设置环境变量
   export PYTORCH_ENABLE_MPS_FALLBACK=1
   ```

### 环境配置

```bash
# 必须在脚本开头添加
export PYTORCH_ENABLE_MPS_FALLBACK=1
```

---

## 📁 文件结构

```
project/
├── model/
│   └── DualMamba.py           # 主模型文件
├── layers/
│   ├── dual_mamba_modules.py  # 核心模块
│   │   ├── MovingAverage
│   │   ├── SeriesDecomposition
│   │   ├── SpectralSimilarity
│   │   ├── GumbelSoftmaxSampler
│   │   ├── SoftAggregation
│   │   ├── SpectralSimilarityEncoder
│   │   ├── PatchEmbeddingSimple
│   │   └── FlattenHead
│   └── mixer_seq_simple.py    # Mamba Block 创建函数
├── scripts/
│   └── DualMamba/
│       └── weather.sh         # 训练脚本
└── requirements.txt
```

---

## 📦 依赖项

```txt
# requirements.txt
numpy>=1.26.4
einops>=0.8.0
scikit-learn>=1.4.2
pandas>=2.2.2
matplotlib>=3.8.2
torch>=2.1.2
transformers>=4.42.3
tqdm>=4.64.1

# macOS 需要使用本地的 mamba-ssm-macos 替代
# 安装方式: cd mamba-ssm-macos && pip install -e .
```

---

## 🚀 训练脚本示例

```bash
#!/bin/bash
# scripts/DualMamba/weather.sh

# 必须：启用 MPS 回退
export PYTORCH_ENABLE_MPS_FALLBACK=1

model_name=DualMamba

python -u run.py \
  --is_training 1 \
  --root_path ./dataset/ \
  --data_path weather.csv \
  --model_id weather_96_96 \
  --model $model_name \
  --data custom \
  --features M \
  --seq_len 96 \
  --pred_len 96 \
  --e_layers 1 \
  --d_layers 2 \
  --enc_in 21 \
  --dec_in 21 \
  --c_out 21 \
  --des 'Exp' \
  --d_model 512 \
  --d_ff 512 \
  --batch_size 32 \
  --learning_rate 0.0001 \
  --train_epochs 10 \
  --patience 3 \
  --itr 1
```

---

## 🔧 已知问题与解决方案

### 1. 损失为 NaN

**原因**：数值不稳定

**解决方案**：
- 使用 `F.softmax(-dist, dim=-1)` 替代 `1.0 / (dist + eps)`
- 在 Gumbel-Softmax 中使用 `clamp` 限制数值范围
- 降低学习率

### 2. MPS 操作不支持

**解决方案**：
```bash
export PYTORCH_ENABLE_MPS_FALLBACK=1
```

### 3. FFT 在 MPS 上报错

**解决方案**：
```python
device = x.device
x_freq = torch.abs(torch.fft.rfft(x.cpu(), dim=-1)).to(device)
```

---

## 📊 数据集格式

CSV 格式，第一列为 `date`，最后一列为目标变量 `OT`：

| date | feature1 | feature2 | ... | OT |
|------|----------|----------|-----|-----|
| 2020-01-01 00:00:00 | 1.2 | 3.4 | ... | 5.6 |

数据集放置位置：`./dataset/weather.csv`

---

## 🎯 与其他模型的关系

DualMamba 可以作为论文的**第一个创新点**，专注于：
- 多变量依赖建模
- 双路径架构设计
- Mamba 在时间序列中的应用

**第二个创新点建议**（与 DualMamba 互补）：
- **CausalMamba**：因果发现与预测的统一框架（可解释性）
- **HierMamba**：层次化时间序列预测
- **MambaFormer**：非平稳时间序列自适应预测

---

## ✅ 实现状态

**实现日期**：2026-01-27

### 已完成的文件

| 文件 | 说明 |
|------|------|
| `layers/dual_mamba_modules.py` | 核心模块实现，包含 MovingAverage、SeriesDecomposition、SpectralSimilarity、GumbelSoftmaxSampler、SoftAggregation、PatchEmbedding、FlattenHead、TemporalDecompositionEncoder、SpectralSimilarityEncoder |
| `model/DualMamba.py` | 主模型实现，包含 Model 类 |
| `model/__init__.py` | 模型导出，添加 DualMamba |
| `experiments/exp_basic.py` | 模型注册，在 model_dict 中添加 DualMamba |
| `scripts/DualMamba/weather.sh` | Weather 数据集训练脚本 |

### 使用方法

```bash
# 1. 确保已安装依赖
cd mamba-ssm-macos && pip install -e .

# 2. 运行训练
bash scripts/DualMamba/weather.sh
```

### 模型接口

```python
# 输入
x_enc: [B, L, N]        # 编码器输入
x_mark_enc: [B, L, D]   # 编码器时间标记
x_dec: [B, L', N]       # 解码器输入
x_mark_dec: [B, L', D]  # 解码器时间标记

# 输出
output: [B, pred_len, N]  # 预测结果
```

---

## 📝 作者备注

- Python 版本要求：>= 3.10
- 设备：Mac M2 (Apple Silicon)
- 需要使用 `mamba-ssm-macos` 替代官方 `mamba-ssm`（官方不支持 macOS）
- 项目使用 `uv` 进行包管理
