# AdaNSMamba模型

<cite>
**本文引用的文件列表**
- [AdaNSMamba.py](file://model/AdaNSMamba.py)
- [adansmamba_modules.py](file://layers/adansmamba_modules.py)
- [dual_mamba_modules.py](file://layers/dual_mamba_modules.py)
- [mixer_seq_simple.py](file://layers/mixer_seq_simple.py)
- [SAMBA.py](file://model/SAMBA.py)
- [exp_basic.py](file://experiments/exp_basic.py)
- [run.py](file://run.py)
- [ECL.sh](file://scripts/AdaNSMamba/ECL.sh)
- [result_long_term_forecast.txt](file://result_long_term_forecast.txt)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
AdaNSMamba（Adaptive Nonlinear Stability Mamba）是一种面向非平稳时间序列预测的端到端模型，其核心创新在于将“频率稳定性”与“通道自适应归一化”两大机制无缝融合进Mamba骨干网络。该模型通过频域稳定性度量引导对高频/低频分量的差异化加权，结合通道维度的自适应仿射变换，显著提升了模型在复杂非平稳场景下的稳定性与预测精度。本文档系统阐述AdaNSMamba的频率稳定性处理机制、自适应频率调节算法、模块设计、激活函数选择与状态空间参数调整策略，并提供与标准SAMBA模型的对比分析及使用示例路径。

## 项目结构
本项目采用“模型层-模块层-实验层-脚本层”的分层组织方式，AdaNSMamba作为新增模型位于模型层，其核心模块位于模块层，实验入口与脚本位于实验层与脚本层。

```mermaid
graph TB
subgraph "模型层"
A1["model/AdaNSMamba.py"]
A2["model/SAMBA.py"]
end
subgraph "模块层"
B1["layers/adansmamba_modules.py"]
B2["layers/dual_mamba_modules.py"]
B3["layers/mixer_seq_simple.py"]
end
subgraph "实验层"
C1["experiments/exp_basic.py"]
C2["run.py"]
end
subgraph "脚本层"
D1["scripts/AdaNSMamba/ECL.sh"]
end
subgraph "结果层"
E1["result_long_term_forecast.txt"]
end
A1 --> B1
A1 --> B2
A1 --> B3
C1 --> A1
C2 --> C1
D1 --> C2
E1 --> C2
```

图表来源
- [AdaNSMamba.py:1-230](file://model/AdaNSMamba.py#L1-L230)
- [adansmamba_modules.py:1-217](file://layers/adansmamba_modules.py#L1-L217)
- [dual_mamba_modules.py:1-384](file://layers/dual_mamba_modules.py#L1-L384)
- [mixer_seq_simple.py:1-293](file://layers/mixer_seq_simple.py#L1-L293)
- [SAMBA.py:1-191](file://model/SAMBA.py#L1-L191)
- [exp_basic.py:1-72](file://experiments/exp_basic.py#L1-L72)
- [run.py:1-223](file://run.py#L1-L223)
- [ECL.sh:1-42](file://scripts/AdaNSMamba/ECL.sh#L1-L42)
- [result_long_term_forecast.txt:1-148](file://result_long_term_forecast.txt#L1-L148)

章节来源
- [AdaNSMamba.py:1-230](file://model/AdaNSMamba.py#L1-L230)
- [adansmamba_modules.py:1-217](file://layers/adansmamba_modules.py#L1-L217)
- [dual_mamba_modules.py:1-384](file://layers/dual_mamba_modules.py#L1-L384)
- [mixer_seq_simple.py:1-293](file://layers/mixer_seq_simple.py#L1-L293)
- [SAMBA.py:1-191](file://model/SAMBA.py#L1-L191)
- [exp_basic.py:1-72](file://experiments/exp_basic.py#L1-L72)
- [run.py:1-223](file://run.py#L1-L223)
- [ECL.sh:1-42](file://scripts/AdaNSMamba/ECL.sh#L1-L42)
- [result_long_term_forecast.txt:1-148](file://result_long_term_forecast.txt#L1-L148)

## 核心组件
- 频域自适应归一化（FrequencyStabilityNorm）：基于FredNormer的频率稳定性度量与可学习加权，实现对DFT系数的实部/虚部分别加权，再经IDFT恢复时域信号，引导模型关注更稳定的频率分量。
- 通道自适应仿射变换（ChannelAdaptiveAffine）：融合CN与ACN思想，对每个通道独立引入可学习仿射参数，并通过通道间余弦相似度注意力动态加权，实现通道维度的自适应归一化。
- Patch Embedding + Mamba Layers：沿用DualMamba的Patch嵌入与Mamba骨干，复用create_block构建多层SSM模块。
- 预测头（FlattenHead）：将编码器输出展平并通过MLP映射到预测长度。
- RevIN反归一化：在预测阶段恢复原始尺度。

章节来源
- [adansmamba_modules.py:13-217](file://layers/adansmamba_modules.py#L13-L217)
- [dual_mamba_modules.py:167-219](file://layers/dual_mamba_modules.py#L167-L219)
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)
- [AdaNSMamba.py:26-230](file://model/AdaNSMamba.py#L26-L230)

## 架构总览
AdaNSMamba的端到端数据流如下：输入时域序列经RevIN归一化后进入频域稳定性归一化模块；随后进行Patch嵌入与位置编码，进入Mamba层堆叠；在预测头之前应用通道自适应仿射变换；最后通过预测头生成多步预测并进行RevIN反归一化。

```mermaid
sequenceDiagram
participant U as "用户"
participant M as "AdaNSMamba.Model"
participant FS as "FrequencyStabilityNorm"
participant PE as "PatchEmbedding"
participant MB as "Mamba Layers"
participant CA as "ChannelAdaptiveAffine"
participant FH as "FlattenHead"
participant RN as "RevIN 反归一化"
U->>M : 输入 x_enc[B,L,N]
M->>M : RevIN 归一化
M->>FS : 频域自适应归一化
FS-->>M : x_norm[B,L,N]
M->>PE : Patch 嵌入 + 位置编码
PE-->>M : [B,N,num_patches,d_model]
M->>MB : 多层Mamba处理
MB-->>M : [B,N,num_patches,d_model]
M->>CA : 通道自适应仿射变换
CA-->>M : [B,N,num_patches,d_model]
M->>FH : 预测头
FH-->>M : [B,N,pred_len]
M->>RN : RevIN 反归一化
RN-->>U : 预测结果 [B,pred_len,N]
```

图表来源
- [AdaNSMamba.py:136-230](file://model/AdaNSMamba.py#L136-L230)
- [adansmamba_modules.py:109-141](file://layers/adansmamba_modules.py#L109-L141)
- [dual_mamba_modules.py:167-195](file://layers/dual_mamba_modules.py#L167-L195)
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)

## 详细组件分析

### 频域自适应归一化（FrequencyStabilityNorm）
- 频率稳定性度量S(k)：在训练集上统计每个频率分量的振幅均值与标准差，定义S(k)=μ(A(k))/σ(A(k))，稳定分量权重更高。
- 可学习加权：对DFT系数的实部与虚部分别施加权重F'_r=F_r⊙(S×W_r+B_r)，F'_i=F_i⊙(S×W_i+B_i)。
- IDFT恢复：将加权后的频域表示经IRFFT恢复到时域，形成新的输入序列。
- 初始化策略：若未计算稳定性度量，则使用当前batch近似初始化，确保训练初期可用。

```mermaid
flowchart TD
Start(["输入 x[B,L,N]"]) --> DFT["计算 rfft(x) 得到 F_complex"]
DFT --> Split["分离实部 F_real 与 虚部 F_imag"]
Split --> Stat{"是否已计算稳定性 S ?"}
Stat --> |否| Init["从当前 batch 近似计算 S"]
Stat --> |是| UseS["使用已缓存的 S"]
Init --> Weight["计算权重 weight_r/weight_i"]
UseS --> Weight
Weight --> Apply["按权重加权 F_real/F_imag"]
Apply --> IRFFT["IRFFT 恢复时域 x_norm"]
IRFFT --> End(["输出 x_norm"])
```

图表来源
- [adansmamba_modules.py:48-141](file://layers/adansmamba_modules.py#L48-L141)

章节来源
- [adansmamba_modules.py:13-141](file://layers/adansmamba_modules.py#L13-L141)

### 通道自适应仿射变换（ChannelAdaptiveAffine）
- 参数设计：支持两种模式：
  - ACN模式：通道特定参数与全局权重相结合，并通过通道间余弦相似度注意力动态加权。
  - CN模式：仅通道特定仿射参数。
- 注意力机制：对输入进行L2归一化后计算通道间相似度矩阵，经softmax获得注意力权重，对通道特定参数进行加权平均，再乘以全局权重。
- 温度参数：控制注意力分布的锐利程度，温度越高越平滑。

```mermaid
flowchart TD
In(["输入 x[B,N,D]"]) --> Norm["L2 归一化"]
Norm --> CosSim["计算通道间余弦相似度矩阵"]
CosSim --> Softmax["softmax(相似度/温度) 得到注意力"]
Softmax --> Expand["扩展通道特定参数到 [B,N,D]"]
Expand --> WeightAvg["按注意力加权平均参数"]
WeightAvg --> Global["乘以全局权重"]
Global --> Affine["仿射变换: out = weight * x + bias"]
Affine --> Out(["输出 [B,N,D]"])
```

图表来源
- [adansmamba_modules.py:144-217](file://layers/adansmamba_modules.py#L144-L217)

章节来源
- [adansmamba_modules.py:144-217](file://layers/adansmamba_modules.py#L144-L217)

### Patch Embedding与Mamba层
- Patch Embedding：将时序切分为patches并投影到d_model，支持可选的补丁填充。
- Mamba层：通过create_block构建多层SSM模块，复用Samba实现与Block封装，支持d_state、use_act等参数。
- 位置编码：在patch维度添加可学习位置向量，增强序列顺序信息。

章节来源
- [dual_mamba_modules.py:167-195](file://layers/dual_mamba_modules.py#L167-L195)
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)
- [AdaNSMamba.py:88-134](file://model/AdaNSMamba.py#L88-L134)

### 预测头与反归一化
- 预测头：将编码器输出展平并通过MLP映射到预测长度，输出形状[B,N,pred_len]，随后转置为[B,pred_len,N]。
- 反归一化：根据训练阶段保存的均值与标准差恢复原始尺度。

章节来源
- [dual_mamba_modules.py:198-219](file://layers/dual_mamba_modules.py#L198-L219)
- [AdaNSMamba.py:125-212](file://model/AdaNSMamba.py#L125-L212)

### 与SAMBA模型的对比
- 结构差异：SAMBA采用双分支（时间分支与变量分支）与混合注意力/SSM，AdaNSMamba则以单一Mamba骨干为主，强调频率稳定性与通道自适应。
- 归一化策略：SAMBA使用RevIN，AdaNSMamba在RevIN基础上增加频域稳定性归一化，进一步提升对非平稳性的鲁棒性。
- 通道处理：SAMBA未显式通道自适应仿射，AdaNSMamba在预测头前引入通道自适应仿射，增强通道间协同。

章节来源
- [SAMBA.py:69-191](file://model/SAMBA.py#L69-L191)
- [AdaNSMamba.py:26-230](file://model/AdaNSMamba.py#L26-L230)

## 依赖关系分析
AdaNSMamba的模块依赖关系如下：

```mermaid
graph LR
A["AdaNSMamba.Model"] --> B["FrequencyStabilityNorm"]
A --> C["PatchEmbedding"]
A --> D["Mamba Layers(create_block)"]
A --> E["ChannelAdaptiveAffine"]
A --> F["FlattenHead"]
D --> G["Samba(SSM)"]
C --> H["einops.rearrange"]
```

图表来源
- [AdaNSMamba.py:21-23](file://model/AdaNSMamba.py#L21-L23)
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)
- [dual_mamba_modules.py:167-195](file://layers/dual_mamba_modules.py#L167-L195)
- [adansmamba_modules.py:13-217](file://layers/adansmamba_modules.py#L13-L217)

章节来源
- [AdaNSMamba.py:21-23](file://model/AdaNSMamba.py#L21-L23)
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)
- [dual_mamba_modules.py:167-195](file://layers/dual_mamba_modules.py#L167-L195)
- [adansmamba_modules.py:13-217](file://layers/adansmamba_modules.py#L13-L217)

## 性能考量
- 频域稳定性度量：建议在首个epoch前使用compute_stability或compute_stability_from_batch计算并缓存S，避免训练初期不稳定。
- 通道自适应仿射：温度参数影响注意力分布，温度过高会降低通道间的差异化，过低可能导致过拟合；可通过验证集调优。
- Patch长度与步长：patch_len与stride影响patch数量与计算开销，需平衡精度与效率。
- Dropout与激活：use_act与dropout影响模型正则化强度，建议在长序列预测中适度提高dropout以缓解过拟合。
- 设备兼容：macOS下需开启MPS回退环境变量，确保FFT与算子兼容。

章节来源
- [adansmamba_modules.py:48-108](file://layers/adansmamba_modules.py#L48-L108)
- [adansmamba_modules.py:156-217](file://layers/adansmamba_modules.py#L156-L217)
- [dual_mamba_modules.py:172-195](file://layers/dual_mamba_modules.py#L172-L195)
- [ECL.sh:4-5](file://scripts/AdaNSMamba/ECL.sh#L4-L5)

## 故障排查指南
- 频域稳定性未计算：若出现NaN或异常波动，检查是否已调用compute_stability或compute_stability_from_batch。
- 设备不兼容：在macOS上运行时需设置环境变量以启用MPS回退。
- 形状不匹配：确保输入x_enc形状为[B,L,N]，并在Patch嵌入前进行正确的维度转换。
- 反归一化错误：确认RevIN的均值与标准差维度与通道数一致，避免广播错误。

章节来源
- [adansmamba_modules.py:109-141](file://layers/adansmamba_modules.py#L109-L141)
- [run.py:1-10](file://run.py#L1-L10)
- [AdaNSMamba.py:151-212](file://model/AdaNSMamba.py#L151-L212)

## 结论
AdaNSMamba通过将频率稳定性度量与通道自适应仿射变换引入Mamba骨干，有效增强了模型对非平稳时间序列的建模能力与稳定性。在多个数据集上，AdaNSMamba在长序列预测任务中展现出良好的潜力，尤其在复杂非平稳场景下优于传统SAMBA。未来可在稳定性度量的在线更新、通道注意力的稀疏化以及多尺度频率建模等方面继续优化。

## 附录

### 使用示例与调参要点
- 训练入口：通过run.py与实验脚本启动训练，AdaNSMamba已在exp_basic.py中注册。
- 实验脚本：AdaNSMamba提供与DualMamba一致的脚本目录，便于对比实验。
- 关键超参数：seq_len、pred_len、enc_in、d_model、e_layers、patch_len、stride、dropout、use_act、temperature、use_adaptive等。

章节来源
- [exp_basic.py:11-29](file://experiments/exp_basic.py#L11-L29)
- [run.py:164-200](file://run.py#L164-L200)
- [ECL.sh:7-41](file://scripts/AdaNSMamba/ECL.sh#L7-L41)
- [AdaNSMamba.py:55-134](file://model/AdaNSMamba.py#L55-L134)

### 频率稳定性检测与自适应参数调节
- 频率稳定性检测：在训练前调用compute_stability或compute_stability_from_batch，统计S(k)并缓存。
- 自适应参数调节：通过ChannelAdaptiveAffine的温度参数与通道相似度注意力动态调整仿射参数，提升通道间协同效果。

章节来源
- [adansmamba_modules.py:48-108](file://layers/adansmamba_modules.py#L48-L108)
- [adansmamba_modules.py:176-217](file://layers/adansmamba_modules.py#L176-L217)

### 与SAMBA的性能对比
- 结果文件展示了不同数据集与预测长度下的MSE/MAE指标，可用于对比AdaNSMamba与DualMamba的性能差异。

章节来源
- [result_long_term_forecast.txt:1-148](file://result_long_term_forecast.txt#L1-L148)