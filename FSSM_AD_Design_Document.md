# FSSM-AD: 基于频域感知状态空间模型的预测驱动异常检测

## 📋 项目概述

FSSM-AD（Frequency-aware State Space Model for Anomaly Detection）是一个基于频域感知状态空间模型的多变量时间序列异常检测模型。它采用**预测驱动**范式，通过预测下一时间步的正常模式，利用预测误差和频域能量偏差联合评估异常程度。

> **备注**：模型缩写 FSSM-AD 为暂定名称，后续写作阶段可能调整以避免与第三章 TSSM 混淆。候选名称包括 FDSSM、FreqSSM、FoSSM 等。

### 核心创新点

1. **频域分片 + Mamba**：首次将频域分片（Frequency Patching）与选择性状态空间模型（Mamba）结合，在频带级别建模序列依赖，保留高频异常信息
2. **能量感知通道融合**：利用频域能量特征指导通道融合权重，自动抑制异常通道对正常通道的干扰，解决 CI/CD 极化问题
3. **双域预测异常评分**：融合时域预测误差和频域能量偏差，同时检测点异常和子序列异常

### 研究动机

**问题 1：现有频域方法粒度过粗**
现有基于频域的异常检测方法（如 FKM-AD）通常对整个频谱进行全局建模，忽略了高频分量中蕴含的局部异常信息。频域分片将频谱切分为多个频带 Patch，使模型能够在不同频率分辨率上独立建模。

**问题 2：通道融合策略的极化效应**
Channel-Independent（CI）策略完全忽略通道间关联，而 Channel-Dependent（CD）策略在异常通道存在时会将异常信号传播到正常通道。能量感知通道融合通过频域能量特征动态调节通道间的信息交互强度。

**问题 3：单一异常评分的局限性**
仅依赖时域预测误差难以同时捕捉瞬时点异常和持续性子序列异常。双域评分机制通过融合时域和频域两个视角的异常信号，提升检测的全面性。

---

## 🏗️ 模型架构

```
输入: x ∈ R^{B × T × N}  (Batch × SeqLen × NumVariables)
                    │
                    ▼
            ┌───────────────┐
            │  RevIN 归一化   │  Instance Normalization
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  FFT + 频域分片  │  FrequencyPatching
            │  [B,N,T] →     │
            │  [B,L,N,2p]   │
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │ Fourier-KAN    │  FourierKANProjection
            │  投影层         │
            │  [B,L,N,2p] →  │
            │  [B,L,N,d]    │
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  能量感知       │  EnergyAwareChannelFusion
            │  通道融合 (×2)  │  沿通道维度 N
            │  [B*L,N,d]    │  → energy_scores
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  Mamba Block   │  MambaEncoderLayer (×3)
            │  频带级序列建模  │  沿频带维度 L
            │  [B*N,L,d]    │
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  门控锐化温度   │  GatedSharpeningTemperature
            │  机制          │
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  重构头         │  FlattenHead_AD
            │  [B,N,L,d] →  │  iFFT + Linear
            │  [B,N,T]      │
            └───────────────┘
                    │
                    ▼
            ┌───────────────┐
            │  RevIN 反归一化 │  Instance Denormalization
            └───────────────┘
                    │
                    ▼
输出: x_recon ∈ R^{B × T × N}, energy_scores ∈ R^{B × L}
```

### 维度变化总览

| 阶段 | 操作 | 输入维度 | 输出维度 |
|------|------|----------|----------|
| 1 | RevIN | [B, T, N] | [B, T, N] |
| 2 | Permute | [B, T, N] | [B, N, T] |
| 3 | FFT + Patching | [B, N, T] | [B, L, N, 2p] |
| 4 | Fourier-KAN | [B, L, N, 2p] | [B, L, N, d] |
| 5 | Reshape | [B, L, N, d] | [B\*L, N, d] |
| 6 | CFM (×2) | [B\*L, N, d] | [B\*L, N, d] |
| 7 | Reshape | [B\*L, N, d] | [B\*N, L, d] |
| 8 | Mamba (×3) | [B\*N, L, d] | [B\*N, L, d] |
| 9 | 门控锐化 | [B\*N, L, d] | [B\*N, L, d] |
| 10 | Reshape | [B\*N, L, d] | [B, N, L, d] |
| 11 | FlattenHead | [B, N, L, d] | [B, N, T] |
| 12 | Permute + RevIN⁻¹ | [B, N, T] | [B, T, N] |

其中：B=batch, T=seq_len, N=n_vars, L=num_patches, p=patch_size, d=d_model

---

## 📦 模块详解

### 1. Instance Normalization (RevIN)

**目的**：消除不同变量和不同样本之间的分布差异，使模型聚焦于时序模式而非绝对数值。

**数学公式**：

归一化：

$$\mu = \frac{1}{T} \sum_{t=1}^{T} x_t, \quad \sigma = \sqrt{\frac{1}{T} \sum_{t=1}^{T} (x_t - \mu)^2 + \epsilon}$$

$$\hat{x}_t = \frac{x_t - \mu}{\sigma}$$

反归一化：

$$\tilde{x}_t = \hat{x}_t \cdot \sigma + \mu$$

其中 $\epsilon = 10^{-5}$ 为数值稳定常数。

---

### 2. FrequencyPatching — 频域分片模块

**来源**：自创的描述性命名。频域分片的思想借鉴自 CATCH（Chen et al., 2024）中对频谱进行 Patch 化处理的思路，但 CATCH 原文中并未使用 "FrequencyPatching" 这一类名。时域 Patching 的概念最早来自 PatchTST（Nie et al., 2023），本模块将其推广到频域。

**目的**：将时间序列经 FFT 变换到频域后，将频谱切分为 $L$ 个频带 Patch，使模型能在不同频率分辨率上独立建模。

**数学公式**：

**Step 1: FFT 变换**

$$X_f = \text{FFT}(x) = X_{\text{real}} + j \cdot X_{\text{imag}}, \quad X_f \in \mathbb{C}^{B \times N \times T}$$

**Step 2: 频域分片**

将实部和虚部分别按滑动窗口切分为 $L$ 个 Patch：

$$L = \left\lfloor \frac{T - p}{s} \right\rfloor + 1$$

其中 $p$ 为 patch_size，$s$ 为 patch_stride。

$$X_{\text{real}}^{(l)} = X_{\text{real}}[:, :, l \cdot s : l \cdot s + p], \quad l = 0, 1, \ldots, L-1$$

$$X_{\text{imag}}^{(l)} = X_{\text{imag}}[:, :, l \cdot s : l \cdot s + p], \quad l = 0, 1, \ldots, L-1$$

**Step 3: 拼接**

$$X_{\text{patch}}^{(l)} = [X_{\text{real}}^{(l)} \| X_{\text{imag}}^{(l)}] \in \mathbb{R}^{B \times N \times 2p}$$

最终输出 $X_{\text{patches}} \in \mathbb{R}^{B \times L \times N \times 2p}$（经 permute 重排）。

```python
class FrequencyPatching(nn.Module):
    def __init__(self, seq_len, patch_size=16, patch_stride=8):
        self.num_patches = (seq_len - patch_size) // patch_stride + 1

    def forward(self, x):
        # x: [B, N, T]
        x_freq = torch.fft.fft(x, dim=-1)
        x_real, x_imag = x_freq.real, x_freq.imag

        # 滑动窗口分片
        x_real_patches = x_real.unfold(-1, self.patch_size, self.patch_stride)
        x_imag_patches = x_imag.unfold(-1, self.patch_size, self.patch_stride)

        # 拼接实部虚部 → [B, N, L, 2p] → permute → [B, L, N, 2p]
        x_patches = torch.cat([x_real_patches, x_imag_patches], dim=-1)
        x_patches = x_patches.permute(0, 2, 1, 3)
        return x_patches, x_real, x_imag
```

---

### 3. FourierKANProjection — Fourier-KAN 投影层

**来源**："Fourier-KAN" 这一核心术语直接来自 FKM-AD（2024）论文，该论文首次将 Kolmogorov-Arnold Network（KAN）与 Fourier 基函数结合用于时间序列异常检测。本模块在 FKM-AD 的 Fourier-KAN 基础上增加了低秩分解（Low-Rank Factorization）以控制参数量，并添加了可学习的缩放因子 $\gamma$。类名中加 "Projection" 后缀以区分。

**目的**：使用 Fourier 基函数增强周期性和非线性表达能力，将频域 Patch 投影到模型维度空间。相比标准线性投影，Fourier-KAN 能更好地捕捉频域特征中的周期性模式。

**数学公式**：

**线性分支**：

$$h_{\text{linear}} = W_{\text{lin}} \cdot x + b_{\text{lin}}, \quad W_{\text{lin}} \in \mathbb{R}^{2p \times d}$$

**Fourier 分支**：

Step 1: 计算 Fourier 基函数

$$\phi(x) = \left[\sin(2\pi f_1 \cdot \frac{x}{\gamma}), \ldots, \sin(2\pi f_F \cdot \frac{x}{\gamma}), \cos(2\pi f_1 \cdot \frac{x}{\gamma}), \ldots, \cos(2\pi f_F \cdot \frac{x}{\gamma})\right]$$

其中 $f_1, \ldots, f_F$ 为均匀分布的频率参数，$F$ = n_freqs，$\gamma$ 为可学习的缩放因子。

Step 2: 展平

$$\phi_{\text{flat}} = \text{flatten}(\phi(x)) \in \mathbb{R}^{2F \cdot 2p}$$

Step 3: 低秩投影

$$h_{\text{fourier}} = U \cdot V \cdot \phi_{\text{flat}} + b, \quad V \in \mathbb{R}^{(4Fp) \times r}, \quad U \in \mathbb{R}^{r \times d}$$

其中 $r$ 为低秩维度（rank），用于控制参数量。

**融合**：

$$h = h_{\text{linear}} + h_{\text{fourier}}$$

```python
class FourierKANProjection(nn.Module):
    def __init__(self, input_dim, d_model, n_freqs=16, rank=8):
        self.linear_proj = nn.Linear(input_dim, d_model)
        self.freqs = torch.linspace(1.0, n_freqs, n_freqs)  # [F]
        self.V = nn.Linear(2 * n_freqs * input_dim, rank, bias=False)
        self.U = nn.Linear(rank, d_model, bias=False)
        self.scale = nn.Parameter(torch.tensor(1.0))

    def forward(self, x):
        # x: [B, L, N, 2p]
        h_linear = self.linear_proj(x)

        x_scaled = x / self.scale
        x_expanded = x_scaled.unsqueeze(-1) * self.freqs * 2 * pi
        fourier_features = cat([sin(x_expanded), cos(x_expanded)], dim=-1)
        fourier_features = fourier_features.reshape(B, L, N, -1)

        h_fourier = self.U(self.V(fourier_features)) + self.bias
        return h_linear + h_fourier
```

---

### 4. EnergyAwareChannelFusion — 能量感知通道融合模块

**来源**：自创的组合命名，融合了两个来源的思想：（1）通道融合机制（Channel Fusion）借鉴自 CATCH（Chen et al., 2024）的 CFM（Channel Fusion Module），包括通道掩码生成器和掩码注意力的设计；（2）能量感知（Energy-Aware）概念借鉴自 FKM-AD（2024）的能量异常分数计算方式。本模块的创新在于将两者结合——用能量特征调制通道融合权重，这一组合设计在两篇原文中均未出现。

**目的**：在频带级别进行通道间信息融合，同时利用频域能量特征动态调节融合权重。能量异常的通道（可能包含异常信号）会被自动降低融合权重，防止异常信号污染正常通道。

**数学公式**：

**Step 1: 能量特征计算**

$$e_n = \text{MLP}_{\text{energy}}(x_n) \in \mathbb{R}, \quad n = 1, \ldots, N$$

$$S_{\text{energy}} = \log\left(1 + \frac{1}{N}\sum_{n=1}^{N} e_n^2\right)$$

**Step 2: 通道掩码生成**（参考 CATCH 的 CFM）

$$m_n = \text{MLP}_{\text{mask}}(x_n) \in \mathbb{R}, \quad n = 1, \ldots, N$$

$$M_{ij} = \sigma\left(\frac{m_i \cdot m_j^T}{\sqrt{d}}\right), \quad i, j = 1, \ldots, N$$

保留自连接：

$$\hat{M}_{ij} = M_{ij} \cdot (1 - I_{ij}) + I_{ij}$$

其中 $I$ 为单位矩阵。

**Step 3: 能量调制**

$$w_n = \sigma(-e_n), \quad n = 1, \ldots, N$$

$$\tilde{M}_{ij} = \hat{M}_{ij} \cdot w_i \cdot w_j$$

能量越大的通道，$w_n$ 越小，融合权重越低。

**Step 4: 掩码注意力**

$$Q = x W_Q, \quad K = x W_K, \quad V = x W_V$$

$$\text{Attn}_{ij} = \frac{Q_i K_j^T}{\sqrt{d_k}} \cdot \tilde{M}_{ij} + (1 - \tilde{M}_{ij}) \cdot (-\infty)$$

$$\text{out} = \text{softmax}(\text{Attn}) \cdot V$$

```python
class EnergyAwareChannelFusion(nn.Module):
    def __init__(self, d_model, n_heads=2, head_dim=64, dropout=0.2):
        self.to_q = nn.Linear(d_model, n_heads * head_dim)
        self.to_k = nn.Linear(d_model, n_heads * head_dim)
        self.to_v = nn.Linear(d_model, n_heads * head_dim)
        self.energy_proj = MLP(d_model → d_model//2 → 1)
        self.mask_generator = MLP(d_model → d_model//2 → 1, sigmoid)

    def forward(self, x):
        # x: [B*L, N, d_model]
        energy = self.energy_proj(x).squeeze(-1)          # [B*L, N]
        energy_score = log(1 + energy.pow(2).mean(-1))     # [B*L, 1]

        mask_logits = self.mask_generator(x)               # [B*L, N, 1]
        channel_mask = sigmoid(mask_logits @ mask_logits.T / sqrt(d))
        channel_mask = channel_mask * (1 - I) + I          # 保留自连接

        energy_weight = sigmoid(-energy)                   # 能量越大权重越小
        energy_mask = energy_weight[:,:,None] * energy_weight[:,None,:]
        channel_mask = channel_mask * energy_mask

        # 掩码多头注意力
        scores = (Q @ K.T) / sqrt(d_k) * channel_mask + (1-channel_mask) * (-inf)
        out = softmax(scores) @ V
        return out, energy_score
```

**数据流**：
```
x [B*L, N, d_model]
    → energy_proj → energy [B*L, N] → energy_score [B*L, 1]
    → mask_generator → channel_mask [B*L, N, N]
    → energy 调制 → final_mask [B*L, N, N]
    → Q/K/V 投影 → 掩码注意力 → out [B*L, N, d_model]
```

---

### 5. SimpleMambaBlock — 纯 PyTorch Mamba 实现

**来源**：基于 Mamba（Gu & Dao, 2023）的公开架构设计。Mamba 是通用的基础序列建模架构，本模块严格按照原论文的选择性状态空间模型（Selective SSM）实现，包括 S4D 初始化、选择性扫描等核心机制。"Simple" 前缀表示这是不依赖 `mamba_ssm` CUDA 包的纯 PyTorch 简化实现。

**目的**：在频带维度上建模序列依赖。使用选择性状态空间模型（Selective SSM / Mamba）替代 Transformer 的自注意力机制，实现线性复杂度的序列建模。

> **注意**：由于 macOS 上 `mamba_ssm` 包不可用（依赖 CUDA），本项目实现了纯 PyTorch 版本的 Mamba Block，包含选择性扫描的逐步循环实现。

**数学公式**：

**Step 1: 输入投影与门控分支**

$$[x', z] = \text{split}(W_{\text{in}} \cdot x), \quad W_{\text{in}} \in \mathbb{R}^{d \times 2d_{\text{inner}}}$$

其中 $d_{\text{inner}} = \text{expand} \times d$，expand 默认为 2。

**Step 2: 因果卷积**

$$x' = \text{Conv1D}(x'), \quad \text{kernel\_size} = 4, \text{causal padding}$$

**Step 3: SSM 参数投影**

$$[\Delta, B, C] = \text{split}(W_x \cdot x')$$

$$\Delta = \text{softplus}(W_{\Delta} \cdot \Delta), \quad \Delta > 0$$

其中 $\Delta \in \mathbb{R}^{B \times L \times d_{\text{inner}}}$ 为步长参数，$B \in \mathbb{R}^{B \times L \times d_{\text{state}}}$ 为输入矩阵，$C \in \mathbb{R}^{B \times L \times d_{\text{state}}}$ 为输出矩阵。

**Step 4: 离散化**

$$\bar{A} = \exp(\Delta \cdot A), \quad A \in \mathbb{R}^{d_{\text{inner}} \times d_{\text{state}}}$$

$$\bar{B} = \Delta \cdot B$$

其中 $A$ 使用 S4D 初始化：$A_{ij} = -j$，以对数形式存储 $A_{\log} = \log(-A)$。

**Step 5: 选择性扫描（递推）**

$$h_t = \bar{A}_t \cdot h_{t-1} + \bar{B}_t \cdot x'_t$$

$$y_t = C_t \cdot h_t$$

其中 $h_t \in \mathbb{R}^{d_{\text{inner}} \times d_{\text{state}}}$ 为隐状态。

**Step 6: 门控输出**

$$\text{out} = W_{\text{out}} \cdot (y + D \cdot x') \odot \text{SiLU}(z)$$

其中 $D \in \mathbb{R}^{d_{\text{inner}}}$ 为跳跃连接参数。

```python
class SimpleMambaBlock(nn.Module):
    def __init__(self, d_model, d_state=16, d_conv=4, expand=2):
        d_inner = expand * d_model
        self.in_proj = nn.Linear(d_model, d_inner * 2)
        self.conv1d = nn.Conv1d(d_inner, d_inner, d_conv, groups=d_inner)
        self.x_proj = nn.Linear(d_inner, dt_rank + d_state * 2)
        self.dt_proj = nn.Linear(dt_rank, d_inner)
        self.A_log = nn.Parameter(log(arange(1, d_state+1)))  # S4D init
        self.D = nn.Parameter(ones(d_inner))
        self.out_proj = nn.Linear(d_inner, d_model)

    def _selective_scan(self, u, delta, A, B, C):
        # 离散化
        dA = exp(einsum('bld,dn->bldn', delta, A))
        dBu = einsum('bld,bln->bldn', delta, B) * u.unsqueeze(-1)
        # 递推扫描
        h = zeros(B, d_inner, d_state)
        for t in range(L):
            h = dA[:,t] * h + dBu[:,t]
            y[t] = einsum('bdn,bn->bd', h, C[:,t])
        return y + u * self.D
```

**MambaEncoderLayer**（带残差连接和 LayerNorm）：

$$\text{out} = x + \text{Dropout}(\text{Mamba}(\text{LayerNorm}(x)))$$

---

### 6. GatedSharpeningTemperature — 门控锐化温度机制

**来源**："Gated Sharpening Temperature" 这一名称和核心机制直接来自 FKM-AD（2024）论文。FKM-AD 原文中提出了门控锐化温度机制用于增强异常信号的区分度。本模块在实现上基本遵循原文设计，使用可学习的温度参数 $\gamma_z$ 和深度可分离卷积进行时间门控。

**目的**：通过可学习的温度参数锐化门控信号，增强异常信号的区分度。在正常模式下门控信号平滑，在异常发生时门控信号被锐化放大。

**数学公式**：

**Step 1: 温度锐化**

$$z' = \frac{z - \bar{z}}{\gamma_z}$$

其中 $\bar{z} = \frac{1}{L}\sum_{l=1}^{L} z_l$ 为均值，$\gamma_z$ 为可学习的温度参数（初始化为 0.5，下限 clamp 为 0.01）。$\gamma_z$ 越小，锐化程度越高。

**Step 2: 时间门控**

$$g_t = \tanh(\text{DWConv1D}(z'))$$

其中 DWConv1D 为深度可分离卷积（depthwise convolution），kernel_size=5。

**Step 3: 幅度调制**

$$x_{\text{out}} = x \odot (1 + \alpha \cdot g_t)$$

其中 $\alpha$ 为可学习的调制系数（初始化为 0.1，clamp 到 [0, 1]）。

```python
class GatedSharpeningTemperature(nn.Module):
    def __init__(self, d_model, conv_kernel=5):
        self.gamma_z = nn.Parameter(tensor(0.5))
        self.gate_conv = nn.Conv1d(d_model, d_model, conv_kernel,
                                   padding=conv_kernel//2, groups=d_model)
        self.alpha = nn.Parameter(tensor(0.1))

    def forward(self, x, z=None):
        if z is None: z = x
        z_sharp = (z - z.mean(dim=1, keepdim=True)) / gamma_z.clamp(min=0.01)
        g_t = tanh(self.gate_conv(z_sharp.T).T)
        return x * (1 + alpha.clamp(0, 1) * g_t)
```

---

### 7. FlattenHead_AD — 异常检测重构头

**来源**：FlattenHead 的设计模式来自 PatchTST（Nie et al., 2023），即将编码器输出展平后通过线性层投影到目标长度。本模块在此基础上进行了改造：（1）分别重构频域实部和虚部；（2）通过 iFFT 变换回时域；（3）使用线性层组合实虚部。这些改造是为适配频域分片架构而自行设计的。

**目的**：将编码器输出重构回频域，再通过 iFFT 变换回时域。

**数学公式**：

**Step 1: 频域重构**

$$\hat{X}_{\text{real}} = \text{MLP}_{\text{real}}(\text{flatten}(x)), \quad \hat{X}_{\text{real}} \in \mathbb{R}^{B \times N \times T}$$

$$\hat{X}_{\text{imag}} = \text{MLP}_{\text{imag}}(\text{flatten}(x)), \quad \hat{X}_{\text{imag}} \in \mathbb{R}^{B \times N \times T}$$

其中 MLP 结构为：Flatten → Linear(L·d, L·d/2) → GELU → Dropout → Linear(L·d/2, T)

**Step 2: iFFT 变换**

$$\hat{X}_f = \hat{X}_{\text{real}} + j \cdot \hat{X}_{\text{imag}}$$

$$\hat{z} = \text{iFFT}(\hat{X}_f) = \hat{z}_{\text{real}} + j \cdot \hat{z}_{\text{imag}}$$

**Step 3: 实虚部组合**

$$\hat{x} = W_{\text{ircom}} \cdot [\hat{z}_{\text{real}} \| \hat{z}_{\text{imag}}], \quad W_{\text{ircom}} \in \mathbb{R}^{2T \times T}$$

```python
class FlattenHead_AD(nn.Module):
    def __init__(self, n_vars, num_patches, d_model, seq_len):
        nf = num_patches * d_model
        self.head_real = MLP(nf → nf//2 → seq_len)
        self.head_imag = MLP(nf → nf//2 → seq_len)
        self.ircom = nn.Linear(seq_len * 2, seq_len)

    def forward(self, x):
        # x: [B, N, L, d_model]
        x_real = self.head_real(x)  # [B, N, T]
        x_imag = self.head_imag(x)  # [B, N, T]
        z = iFFT(complex(x_real, x_imag))
        return self.ircom(cat([z.real, z.imag], dim=-1))
```

---

### 8. DualDomainAnomalyScorer — 双域异常评分器

**来源**：自创模块。时域预测误差是异常检测领域的通用做法（如 LSTM-AD、OmniAnomaly 等），频域能量分数的计算方式参考 FKM-AD 的能量异常分数公式。"双域融合"的评分策略是本模型的原创设计，在已知文献中未见相同的组合方式。

**目的**：融合时域预测误差和频域能量偏差，生成最终的异常分数。

**数学公式**：

**时域预测误差**：

$$S_{\text{temp}}(t) = \frac{1}{N} \sum_{n=1}^{N} (x_{t,n} - \hat{x}_{t,n})^2$$

**频域能量分数**（来自 CFM 模块）：

$$S_{\text{energy}}(l) = \log\left(1 + \frac{1}{N}\sum_{n=1}^{N} e_{l,n}^2\right)$$

通过线性插值将频带级能量分数对齐到时间步维度：

$$S_{\text{energy}}(t) = \text{Interpolate}(S_{\text{energy}}, T)$$

**融合评分**：

$$S(t) = S_{\text{temp}}(t) + \lambda \cdot S_{\text{energy}}(t)$$

其中 $\lambda$ 为融合系数，默认 0.2。

```python
class DualDomainAnomalyScorer(nn.Module):
    def __init__(self, score_lambda=0.2):
        self.score_lambda = score_lambda

    def forward(self, x_true, x_pred, energy_scores=None):
        temp_score = mean((x_true - x_pred) ** 2, dim=-1)  # [B, T]
        if energy_scores is not None:
            energy_interp = interpolate(energy_scores, size=T)  # [B, T]
            score = temp_score + self.score_lambda * energy_interp
        else:
            score = temp_score
        return score
```

---

## 🔄 训练与推理流程

### 训练阶段

**范式**：预测驱动（Prediction-based）

在训练阶段，模型仅使用正常数据进行训练。输入一段时间窗口 $x_{1:T}$，模型输出重构 $\hat{x}_{1:T}$，训练目标为最小化重构误差：

$$\mathcal{L} = \frac{1}{B \cdot T \cdot N} \sum_{b,t,n} (x_{b,t,n} - \hat{x}_{b,t,n})^2$$

### 推理阶段

1. 对测试数据进行前向传播，得到重构输出 $\hat{x}$ 和能量分数 $S_{\text{energy}}$
2. 计算双域异常分数 $S(t)$
3. 使用 Point-Adjust 协议确定阈值并评估

**Point-Adjust F1 评估协议**：

$$\text{threshold} = \text{Percentile}(S, 100 - r)$$

其中 $r$ 为异常比例。对于每个真实异常段 $[s, e]$，如果预测在该段内至少有一个时间步被标记为异常，则整个段都被视为正确检测。

---

## ⚙️ 配置参数

| 参数 | 类型 | 默认值 | 说明 |
|------|------|--------|------|
| `seq_len` | int | 192 | 输入序列长度 |
| `enc_in` | int | 38 | 输入变量数 |
| `d_model` | int | 128 | 模型隐藏维度 |
| `patch_size` | int | 16 | 频域 Patch 大小 |
| `patch_stride` | int | 8 | 频域 Patch 步长 |
| `e_layers` | int | 3 | Mamba 编码器层数 |
| `d_state1` | int | 16 | SSM 状态维度 |
| `d_ff` | int | 128 | 前馈网络维度 |
| `n_heads` | int | 2 | CFM 注意力头数 |
| `head_dim` | int | 64 | 每个注意力头的维度 |
| `n_freqs` | int | 16 | Fourier-KAN 频率数 |
| `dropout` | float | 0.2 | Dropout 率 |
| `score_lambda` | float | 0.2 | 双域评分融合系数 |

### 派生参数

| 参数 | 计算公式 | 默认值 |
|------|----------|--------|
| `num_patches` (L) | (seq_len - patch_size) / patch_stride + 1 | 23 |
| `d_inner` | expand × d_model | 256 |
| `dt_rank` | ceil(d_model / 16) | 8 |
| `fourier_dim` | 2 × n_freqs × input_dim | 1024 |

### 模型参数量

标准配置（seq_len=192, enc_in=38, d_model=128）下，模型总参数量约 **984 万**。

---

## 📊 实验设置

### 数据集

| 数据集 | 来源 | 维度 | 训练集 | 测试集 | 异常比例 |
|--------|------|------|--------|--------|----------|
| SMD | 服务器监控 | 38 | ~700K | ~700K | ~4.2% |
| MSL | 火星探测器 | 55 | ~58K | ~73K | ~10.5% |
| SMAP | 土壤湿度 | 25 | ~135K | ~427K | ~13.1% |
| SWaT | 水处理系统 | 51 | ~496K | ~449K | ~11.8% |
| PSM | 服务器监控 | 25 | ~132K | ~87K | ~27.8% |

### 评估指标

- **Precision (P)**：预测为异常的样本中真正异常的比例
- **Recall (R)**：真实异常样本中被正确检测的比例
- **F1-Score**：P 和 R 的调和平均
- 采用 **Point-Adjust** 评估协议

### 基线方法

| 方法 | 类别 | 年份 |
|------|------|------|
| CATCH | 频域+通道融合 | 2024 |
| FKM-AD | Fourier-KAN | 2024 |
| DCdetector | 双通道对比 | 2023 |
| TimesNet | 时频变换 | 2023 |
| PatchTST | Patch+Transformer | 2023 |
| Anomaly Transformer | 异常注意力 | 2022 |
| FEDformer | 频域增强 | 2022 |
| Autoformer | 自相关 | 2021 |

---

## 🍎 macOS Apple Silicon 适配注意事项

### MPS 不支持的操作

1. **FFT 操作** (`torch.fft.fft` / `torch.fft.ifft`)
   ```python
   # 解决方案：在 CPU 上执行
   device = x.device
   x_freq = torch.fft.fft(x.cpu().float(), dim=-1)
   x_real = x_freq.real.to(device)
   ```

2. **Mamba 选择性扫描**
   ```python
   # 纯 PyTorch 实现，不依赖 mamba_ssm 包
   # 逐步循环实现选择性扫描，CPU/MPS 均可运行
   for t in range(L):
       h = dA[:,t] * h + dBu[:,t]
       y[t] = einsum('bdn,bn->bd', h, C[:,t])
   ```

### 环境配置

```bash
# 必须在脚本开头添加（处理 unfold_backward 等不支持的操作）
export PYTORCH_ENABLE_MPS_FALLBACK=1
```

---

## 📁 文件结构

```
SAMBA/
├── model/
│   └── FSSM_AD.py              # 主模型（Model 类）
├── layers/
│   └── fssm_ad_modules.py      # 核心模块
│       ├── FrequencyPatching
│       ├── FourierKANProjection
│       ├── EnergyAwareChannelFusion
│       ├── GatedSharpeningTemperature
│       ├── DualDomainAnomalyScorer
│       ├── SimpleMambaBlock
│       ├── MambaEncoderLayer
│       └── FlattenHead_AD
├── run_anomaly.py               # 训练/推理入口
├── test_fssm_ad.py              # 模型测试脚本
└── FSSM_AD_Design_Document.md   # 本文档
```
