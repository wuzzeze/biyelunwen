# AdaNSMamba 第四章写作准备文档

本文档整合了为撰写硕士论文第四章（AdaNSMamba 方法）所需的全部准备材料，包括研究背景、模型设计、写作结构参考等。

---

## 一、AdaNSMamba 模型概述

### 1.1 模型名称
- **全称**: Adaptive Non-Stationary Mamba (自适应非平稳 Mamba)
- **简称**: AdaNSMamba
- **定位**: 基于状态空间模型的多变量时间序列预测方法（第二个研究工作）

### 1.2 核心创新点
AdaNSMamba 采用"缝合怪"策略，融合两篇顶会论文的核心技术：

1. **FrequencyStabilityNorm (频域稳定性归一化)**
   - 来源: FredNormer (ICLR 2025 Under Review)
   - 核心思想: 在频域中处理非平稳性，通过频率稳定性度量自适应加权频率分量
   - 公式: S(k) = μ(A(k)) / σ(A(k))，加权 F'_r = F_r ⊙ (S × W_r + B_r)

2. **ChannelAdaptiveAffine (通道自适应仿射变换)**
   - 来源: Channel Normalization (ICML 2025)
   - 核心思想: 通过通道间余弦相似度注意力机制，为每个通道分配自适应的归一化参数
   - 融合了 CN (Channel Normalization) 和 ACN (Adaptive Channel Normalization)

### 1.3 模型架构

```
输入 x [B, L, N]
    │
    ▼ FrequencyStabilityNorm (频域自适应归一化)
    │   ├── 1D 差分 → DFT → 拆分实部/虚部
    │   ├── 频率稳定性度量 S(k) = μ(A(k))/σ(A(k))
    │   ├── 可学习加权层 Linear_r, Linear_i
    │   └── IDFT 恢复时域
    │
    ▼ RevIN (时域归一化)
    │
    ▼ Patch Embedding
    │   ├── 转置 [B, L, N] → [B, N, L]
    │   ├── Unfold 切 Patch (patch_len=16, stride=8)
    │   ├── Linear 投影 → [B, N, num_patches, d_model]
    │   └── + Positional Embedding
    │
    ▼ Mamba Layers × e_layers (每层后接 ChannelAdaptiveAffine)
    │   ├── Samba SSM Layer (选择性状态空间模型)
    │   ├── 残差合并
    │   ├── Reshape: [B×N, P, D] → [B×P, N, D]
    │   ├── ChannelAdaptiveAffine (通道自适应仿射变换)
    │   │   ├── 标准归一化
    │   │   ├── 通道间余弦相似度 → Softmax 注意力
    │   │   ├── 自适应加权仿射参数
    │   │   └── 应用全局权重
    │   └── Reshape 回: [B×P, N, D] → [B×N, P, D]
    │
    ▼ FlattenHead (预测头)
    │   ├── LayerNorm → Reshape → Flatten
    │   └── MLP: Linear → GELU → Dropout → Linear
    │
    ▼ RevIN 反归一化
    │
    ▼ 输出 ŷ [B, pred_len, N]
```

---

## 二、研究背景与痛点

### 2.1 时间序列预测的核心挑战

#### 挑战一：非平稳性问题 (Non-stationarity)
- **问题描述**: 时间序列数据通常表现出动态和演化的模式，导致训练、测试和未来数据分布之间存在差异
- **现有方法局限**: 
  - 时域归一化方法（如 RevIN）对所有频率分量进行均匀缩放
  - 难以区分稳定和不稳定的频率成分
  - 无法识别对鲁棒预测有贡献的关键频率分量
- **来源论文**: FredNormer (ICLR 2025)

#### 挑战二：通道可识别性问题 (Channel Identifiability)
- **问题描述**: 现有模型难以区分不同的时间序列变量（通道），对相同输入产生相同输出
- **现有方法局限**:
  - Layer Normalization 在所有通道上共享仿射变换参数
  - 朴素的通道标识符方法效果有限
  - 固定参数无法捕获通道的动态特性
- **来源论文**: Channel Normalization (ICML 2025)

#### 挑战三：长序列建模效率
- **问题描述**: Transformer 的注意力机制导致计算复杂度随序列长度二次增长
- **解决方案**: 采用 Mamba (状态空间模型) 实现线性复杂度的长序列建模
- **来源论文**: Mamba (NeurIPS 2023)

### 2.2 AdaNSMamba 的解决方案

| 挑战 | 现有方法局限 | AdaNSMamba 解决方案 |
|------|-------------|-------------------|
| 非平稳性 | 时域归一化均匀缩放所有频率 | FrequencyStabilityNorm: 频域自适应加权 |
| 通道可识别性 | LN 参数共享，无法区分通道 | ChannelAdaptiveAffine: 通道自适应仿射 |
| 长序列效率 | Transformer O(n²) 复杂度 | Mamba SSM: O(n) 线性复杂度 |

---

## 三、核心模块详解

### 3.1 FrequencyStabilityNorm

#### 理论基础
FredNormer 论文证明：时域 z-score 归一化对所有非零频率分量进行均匀缩放，无法区分稳定和不稳定的频率成分。

#### 频率稳定性度量
$$S(k) = \frac{\mu(A(k))}{\sigma(A(k))}$$

其中：
- $A(k)$ 是第 $k$ 个频率分量的幅度
- $\mu(A(k))$ 是该频率幅度在训练集上的均值
- $\sigma(A(k))$ 是该频率幅度在训练集上的标准差
- $S(k)$ 越大，表示该频率越稳定，应被放大

#### 可学习加权层
$$F'_r = F_r \odot (S \times W_r + B_r)$$
$$F'_i = F_i \odot (S \times W_i + B_i)$$

其中 $W_r, B_r, W_i, B_i$ 是可学习参数。

#### 实现要点
1. 输入先做 1D 差分去趋势
2. 使用 `torch.fft.rfft` 进行 DFT
3. 分离实部和虚部分别加权
4. 使用 `torch.fft.irfft` 恢复时域

### 3.2 ChannelAdaptiveAffine

#### 理论基础
Channel Normalization 论文指出：为每个通道分配不同的归一化参数可以增强模型的通道可识别性。ACN 进一步通过输入自适应的方式动态调整参数。

#### 通道间余弦相似度
$$\text{cosine\_sim}_{ij} = \frac{x_i \cdot x_j}{\|x_i\| \|x_j\|}$$

#### 注意力加权
$$\text{attention} = \text{softmax}(\text{cosine\_sim} / \tau)$$

其中 $\tau$ 是温度参数。

#### 自适应仿射变换
$$\text{avg\_weight} = \text{attention} \times \text{weight}_c$$
$$\text{avg\_bias} = \text{attention} \times \text{bias}_c$$
$$x_{out} = \text{avg\_weight} \odot x_{norm} + \text{avg\_bias}$$

#### 实现要点
1. 先进行标准归一化（减均值除标准差）
2. 计算通道间余弦相似度矩阵
3. 通过 Softmax 得到注意力权重
4. 加权聚合通道特定的仿射参数
5. 应用全局权重进行最终变换

---

## 四、第四章写作结构参考

### 4.1 推荐章节结构

```
第四章 基于自适应非平稳状态空间模型的多变量时间序列预测方法

4.1 研究动机
    - 非平稳性问题的深入分析
    - 通道可识别性问题的阐述
    - 现有方法的局限性总结
    - 本章研究目标

4.2 AdaNSMamba 模型
    4.2.1 模型整体框架
        - 架构图
        - 数据流说明
        - 设计理念
    4.2.2 频域稳定性归一化模块
        - 理论分析
        - 频率稳定性度量
        - 可学习加权层
        - 与时域归一化的对比
    4.2.3 通道自适应仿射变换模块
        - 通道可识别性分析
        - 余弦相似度注意力机制
        - 自适应参数聚合
        - 与 Layer Normalization 的对比
    4.2.4 Mamba 时序建模
        - 状态空间模型基础
        - Patch Embedding
        - 选择性状态空间机制

4.3 实验与分析
    4.3.1 数据集和评价指标
        - 数据集介绍（7个基准数据集）
        - 评价指标（MSE, MAE）
        - 实现细节
    4.3.2 对比实验
        - 与基线方法对比
        - 结果分析
        - 可视化对比
    4.3.3 消融实验
        - FrequencyStabilityNorm 的贡献
        - ChannelAdaptiveAffine 的贡献
        - 各模块组合分析
    4.3.4 参数敏感性分析
        - 温度参数 τ 的影响
        - 层数 e_layers 的影响
        - patch_len 和 stride 的影响

4.4 本章小结
```

### 4.2 写作要点

#### 研究动机写法
- 先阐述问题背景和重要性
- 指出现有方法的具体不足
- 说明本章研究的必要性
- 可以结合具体例子或图示说明问题

**示例开头**:
> 尽管第三章提出的 TSSM 模型在多变量时间序列预测任务上取得了显著的性能提升，但现有方法在处理非平稳时间序列时仍面临两个关键挑战...

#### 方法介绍写法
- 先给出整体架构图和概述
- 按模块逐一详细介绍
- 每个模块包含：动机、理论分析、数学公式、实现细节
- 使用公式编号，便于后续引用

#### 实验部分写法
- 数据集介绍要详细，包含统计信息表格
- 对比实验使用三线表，最优结果加粗
- 消融实验设计要系统，每个变体有明确定义
- 可视化分析要直观，配合文字解释

#### 本章小结写法
- 总结本章的主要工作和贡献
- 概括实验结果和发现
- 可以简要提及方法的局限性

---

## 五、消融实验设计

### 5.1 消融变体定义

| 变体名称 | 说明 |
|---------|------|
| AdaNSMamba (Full) | 完整模型 |
| w/o FreqNorm | 移除 FrequencyStabilityNorm，使用标准 RevIN |
| w/o ChannelAffine | 移除 ChannelAdaptiveAffine，使用标准 LayerNorm |
| w/o Both | 同时移除两个模块，仅保留 Mamba 骨干 |
| FreqNorm Only | 仅使用 FrequencyStabilityNorm |
| ChannelAffine Only | 仅使用 ChannelAdaptiveAffine |

### 5.2 预期分析维度

1. **频域归一化的贡献**: 对比 Full vs w/o FreqNorm
2. **通道自适应的贡献**: 对比 Full vs w/o ChannelAffine
3. **两模块的协同效应**: 对比 Full vs (FreqNorm Only + ChannelAffine Only)
4. **与纯 Mamba 的对比**: 对比 Full vs w/o Both

---

## 六、与第三章 TSSM 的关系

### 6.1 定位差异

| 方面 | TSSM (第三章) | AdaNSMamba (第四章) |
|------|--------------|-------------------|
| 核心思想 | 双分支并行架构 | 单分支 + 双重归一化 |
| 时间建模 | TDE (序列分解 + Mamba) | Mamba + FreqNorm |
| 变量建模 | SSE (频谱相似度 + 软聚合) | ChannelAdaptiveAffine |
| 融合方式 | 门控融合 | 层内融合 |
| 复杂度 | 较高（双分支） | 较低（单分支） |

### 6.2 论文行文衔接

第四章开头应承接第三章：
> 第三章提出的 TSSM 模型通过双分支并行架构有效地解耦了时间维度和变量维度的依赖建模。然而，该方法在处理非平稳时间序列时，仍然依赖于时域归一化方法，可能无法充分捕获频域中的稳定模式。此外，双分支架构虽然有效，但也带来了较高的计算开销。针对这些问题，本章提出了一种更轻量级的方法...

---

## 七、参考文献要点

### 7.1 核心引用

1. **FredNormer** (ICLR 2025 Under Review)
   - 频域归一化的理论基础
   - 频率稳定性度量的定义

2. **Channel Normalization** (ICML 2025)
   - 通道可识别性问题的提出
   - CN/ACN/PCN 的设计

3. **Mamba** (NeurIPS 2023)
   - 状态空间模型的基础
   - 选择性状态空间机制

4. **RevIN** (ICLR 2022)
   - 可逆实例归一化
   - 时域归一化的基线

5. **PatchTST** (ICLR 2023)
   - Patch Embedding 的设计
   - 通道独立策略

### 7.2 背景引用

- iTransformer: 变量维度注意力
- Autoformer: 序列分解
- TimeMixer: 多分辨率建模
- SDE: 依赖解耦编码

---

## 八、代码文件对应

| 论文内容 | 代码文件 |
|---------|---------|
| 模型主体 | `model/AdaNSMamba.py` |
| FrequencyStabilityNorm | `layers/adansmamba_modules.py` |
| ChannelAdaptiveAffine | `layers/adansmamba_modules.py` |
| Mamba 层 | `layers/mixer_seq_simple.py` |
| Patch Embedding | `layers/dual_mamba_modules.py` |
| FlattenHead | `layers/dual_mamba_modules.py` |
| 实验脚本 | `scripts/AdaNSMamba/*.sh` |

---

## 九、待办事项

- [ ] 设计合理的实验数据（用户后续提供）
- [ ] 绘制 AdaNSMamba 架构图
- [ ] 绘制 FrequencyStabilityNorm 模块图
- [ ] 绘制 ChannelAdaptiveAffine 模块图
- [ ] 准备对比实验结果表格
- [ ] 准备消融实验结果表格
- [ ] 准备可视化图（预测曲线、热力图等）

---

*文档创建时间: 2026-03-20*
*最后更新: 2026-03-20*
