# AdaNSMamba模型脚本

<cite>
**本文档引用的文件**
- [AdaNSMamba.py](file://model/AdaNSMamba.py)
- [adansmamba_modules.py](file://layers/adansmamba_modules.py)
- [dual_mamba_modules.py](file://layers/dual_mamba_modules.py)
- [samba_simple.py](file://layers/samba_simple.py)
- [run.py](file://run.py)
- [weather.sh](file://scripts/AdaNSMamba/weather.sh)
- [ETTh1.sh](file://scripts/AdaNSMamba/ETTh1.sh)
- [ETTh2.sh](file://scripts/AdaNSMamba/ETTh2.sh)
- [ETTm1.sh](file://scripts/AdaNSMamba/ETTm1.sh)
- [ETTm2.sh](file://scripts/AdaNSMamba/ETTm2.sh)
- [ECL.sh](file://scripts/AdaNSMamba/ECL.sh)
- [Exchange.sh](file://scripts/AdaNSMamba/Exchange.sh)
- [Solar.sh](file://scripts/AdaNSMamba/Solar.sh)
- [Traffic.sh](file://scripts/AdaNSMamba/Traffic.sh)
</cite>

## 目录
1. [简介](#简介)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考虑](#性能考虑)
8. [故障排除指南](#故障排除指南)
9. [结论](#结论)
10. [附录](#附录)

## 简介
本文件系统性地梳理AdaNSMamba模型的训练脚本与实现，覆盖以下方面：
- AdaNSMamba模型的脚本结构与参数配置
- 频域稳定性处理与通道自适应仿射变换两大核心机制
- 针对weather、ETTh1、ETTh2、ETTm1、ETTm2、ECL、Exchange、Solar、Traffic等数据集的训练脚本与参数建议
- AdaNSMamba与标准SAMBA模型的参数差异与使用场景
- 实验设计方法、执行流程、结果分析与性能比较指导

## 项目结构
AdaNSMamba位于仓库的CN分支下，训练脚本集中在scripts/AdaNSMamba目录，核心模型与模块位于model与layers目录，入口脚本为run.py。

```mermaid
graph TB
A["run.py<br/>训练入口"] --> B["Experiments<br/>实验类"]
B --> C["AdaNSMamba 模型<br/>model/AdaNSMamba.py"]
C --> D["频率稳定性归一化<br/>layers/adansmamba_modules.py"]
C --> E["通道自适应仿射<br/>layers/adansmamba_modules.py"]
C --> F["Patch嵌入与预测头<br/>layers/dual_mamba_modules.py"]
C --> G["Mamba块构建<br/>layers/samba_simple.py"]
A --> H["各数据集脚本<br/>scripts/AdaNSMamba/*.sh"]
```

**图表来源**
- [run.py:18-200](file://run.py#L18-L200)
- [AdaNSMamba.py:55-230](file://model/AdaNSMamba.py#L55-L230)
- [adansmamba_modules.py:13-217](file://layers/adansmamba_modules.py#L13-L217)
- [dual_mamba_modules.py:167-200](file://layers/dual_mamba_modules.py#L167-L200)
- [samba_simple.py:102-200](file://layers/samba_simple.py#L102-L200)

**章节来源**
- [run.py:18-200](file://run.py#L18-L200)
- [weather.sh:1-42](file://scripts/AdaNSMamba/weather.sh#L1-L42)
- [ETTh1.sh:1-43](file://scripts/AdaNSMamba/ETTh1.sh#L1-L43)
- [ETTh2.sh:1-42](file://scripts/AdaNSMamba/ETTh2.sh#L1-L42)
- [ETTm1.sh:1-42](file://scripts/AdaNSMamba/ETTm1.sh#L1-L42)
- [ETTm2.sh:1-42](file://scripts/AdaNSMamba/ETTm2.sh#L1-L42)
- [ECL.sh:1-42](file://scripts/AdaNSMamba/ECL.sh#L1-L42)
- [Exchange.sh:1-42](file://scripts/AdaNSMamba/Exchange.sh#L1-L42)
- [Solar.sh:1-42](file://scripts/AdaNSMamba/Solar.sh#L1-L42)
- [Traffic.sh:1-42](file://scripts/AdaNSMamba/Traffic.sh#L1-L42)

## 核心组件
- AdaNSMamba模型主体：负责完整的前向流程，包括时域RevIN归一化、频域稳定性归一化、Patch嵌入、Mamba层、通道自适应仿射、预测头以及反归一化。
- 频率稳定性归一化模块：基于FredNormer的频率稳定性度量与可学习加权，实现频域自适应归一化。
- 通道自适应仿射模块：融合ChannelNormalization与ACN思想，按通道动态调整仿射参数。
- Patch嵌入与预测头：将序列切分为patch并投影到高维空间，最终通过FlattenHead完成预测。
- Mamba块构建：基于轻量Mamba实现，支持激活开关与中间维度配置。

**章节来源**
- [AdaNSMamba.py:26-230](file://model/AdaNSMamba.py#L26-L230)
- [adansmamba_modules.py:13-217](file://layers/adansmamba_modules.py#L13-L217)
- [dual_mamba_modules.py:167-200](file://layers/dual_mamba_modules.py#L167-L200)
- [samba_simple.py:102-200](file://layers/samba_simple.py#L102-L200)

## 架构总览
AdaNSMamba的训练与推理流程如下：

```mermaid
sequenceDiagram
participant U as "用户"
participant R as "run.py"
participant EXP as "实验类"
participant M as "AdaNSMamba模型"
participant FSN as "FrequencyStabilityNorm"
participant PA as "PatchEmbedding"
participant MB as "Mamba块"
participant CA as "ChannelAdaptiveAffine"
participant FH as "FlattenHead"
U->>R : 执行*.sh脚本
R->>EXP : 初始化参数与日志
EXP->>M : 创建模型实例
U->>EXP : 开始训练/测试
EXP->>M : forward(x_enc,...)
M->>M : RevIN时域归一化
M->>FSN : 频域稳定性归一化
M->>PA : Patch嵌入
M->>MB : 多层Mamba处理
MB-->>M : 特征序列
M->>CA : 通道自适应仿射
M->>FH : 预测头
FH-->>M : 预测[B,N,pred_len]
M->>M : 反归一化
M-->>EXP : 预测结果
EXP-->>U : 日志与指标
```

**图表来源**
- [run.py:164-200](file://run.py#L164-L200)
- [AdaNSMamba.py:136-230](file://model/AdaNSMamba.py#L136-L230)
- [adansmamba_modules.py:109-141](file://layers/adansmamba_modules.py#L109-L141)
- [dual_mamba_modules.py:167-200](file://layers/dual_mamba_modules.py#L167-L200)
- [samba_simple.py:191-200](file://layers/samba_simple.py#L191-L200)

## 详细组件分析

### AdaNSMamba模型类
- 数据流：输入[B,L,N] → 时域RevIN → 频域稳定性归一化 → Patch嵌入 → Mamba层 → 通道自适应仿射 → 预测头 → 反归一化 → 输出[B,pred_len,N]
- 关键超参：层数e_layers、d_model、d_ff、d_state1、patch_len、stride、dropout、use_act、temperature、use_adaptive_cn
- 与DualMamba的差异：采用FrequencyStabilityNorm与ChannelAdaptiveAffine替换其频谱相似度与软聚合模块；Mamba层由通用块构建函数创建

```mermaid
classDiagram
class Model{
+int seq_len
+int pred_len
+int enc_in
+int d_model
+int patch_len
+int stride
+int num_patches
+int e_layers
+d_state1
+d_ff
+dropout
+use_act
+temperature
+use_adaptive_cn
+forward(x_enc,x_mark_enc,x_dec,x_mark_dec)
+forecast(x_enc,x_mark_enc,x_dec,x_mark_dec)
}
class FrequencyStabilityNorm{
+compute_stability(dataloader)
+compute_stability_from_batch(x)
+forward(x)
}
class ChannelAdaptiveAffine{
+use_adaptive
+temperature
+forward(x)
}
class PatchEmbedding{
+forward(x)
}
class FlattenHead{
+forward(x)
}
class create_block{
+forward(x,residual)
}
Model --> FrequencyStabilityNorm : "使用"
Model --> PatchEmbedding : "使用"
Model --> create_block : "使用"
Model --> ChannelAdaptiveAffine : "使用"
Model --> FlattenHead : "使用"
```

**图表来源**
- [AdaNSMamba.py:55-230](file://model/AdaNSMamba.py#L55-L230)
- [adansmamba_modules.py:13-217](file://layers/adansmamba_modules.py#L13-L217)
- [dual_mamba_modules.py:167-200](file://layers/dual_mamba_modules.py#L167-L200)
- [samba_simple.py:102-200](file://layers/samba_simple.py#L102-L200)

**章节来源**
- [AdaNSMamba.py:26-230](file://model/AdaNSMamba.py#L26-L230)

### 频率稳定性归一化模块
- 功能：基于FFT振幅的均值/标准差比值计算频率稳定性度量S(k)，对实部与虚部分别加权后再IDFT恢复时域
- 训练期：可从dataloader统计S或从单个batch近似计算；推理期若未计算则自动回退到近似计算
- 参数：S缓冲区、可学习权重W_r/B_r/W_i/B_i

```mermaid
flowchart TD
Start(["进入 forward"]) --> Check["是否已计算稳定性?"]
Check --> |否| ComputeBatch["从当前batch计算S"]
Check --> |是| DFT["对输入做RFFT"]
ComputeBatch --> DFT
DFT --> Weight["按S对实部/虚部分别加权"]
Weight --> IDFT["IRFFT恢复时域"]
IDFT --> End(["返回归一化序列"])
```

**图表来源**
- [adansmamba_modules.py:48-141](file://layers/adansmamba_modules.py#L48-L141)

**章节来源**
- [adansmamba_modules.py:13-141](file://layers/adansmamba_modules.py#L13-L141)

### 通道自适应仿射模块
- 功能：在ACN模式下，基于通道间余弦相似度计算注意力权重，对通道特定仿射参数进行加权平均，并乘以全局权重；在CN模式下直接使用通道特定仿射
- 参数：use_adaptive、temperature、通道特定权重与偏置、全局权重与偏置

```mermaid
flowchart TD
Start(["进入 forward"]) --> Normalize["输入归一化"]
Normalize --> CosSim["计算通道间余弦相似度"]
CosSim --> Softmax["softmax 得到注意力"]
Softmax --> WeightAvg["按注意力加权平均通道参数"]
WeightAvg --> GlobalWeight["乘以全局权重"]
GlobalWeight --> Affine["仿射变换"]
Affine --> End(["输出"])
```

**图表来源**
- [adansmamba_modules.py:144-217](file://layers/adansmamba_modules.py#L144-L217)

**章节来源**
- [adansmamba_modules.py:144-217](file://layers/adansmamba_modules.py#L144-L217)

### Patch嵌入与预测头
- PatchEmbedding：将[B,N,L]切分为patch并线性投影至d_model，stride控制重叠程度
- FlattenHead：将[B,N,d_model,num_patches]展平并通过全连接映射到[pred_len]

**章节来源**
- [dual_mamba_modules.py:167-200](file://layers/dual_mamba_modules.py#L167-L200)

### Mamba块构建
- 通过通用块构造函数创建多层Mamba块，支持use_act与中间维度配置

**章节来源**
- [samba_simple.py:102-200](file://layers/samba_simple.py#L102-L200)

## 依赖关系分析
- AdaNSMamba依赖FrequencyStabilityNorm与ChannelAdaptiveAffine两个自定义模块
- PatchEmbedding与FlattenHead来自DualMamba模块
- Mamba块由通用构建函数提供
- 训练入口run.py统一解析参数并调度实验

```mermaid
graph LR
RUN["run.py"] --> EXP["实验类"]
EXP --> MODEL["AdaNSMamba.py"]
MODEL --> FSN["adansmamba_modules.py"]
MODEL --> DM["dual_mamba_modules.py"]
MODEL --> SB["samba_simple.py"]
```

**图表来源**
- [run.py:18-200](file://run.py#L18-L200)
- [AdaNSMamba.py:55-230](file://model/AdaNSMamba.py#L55-L230)
- [adansmamba_modules.py:13-217](file://layers/adansmamba_modules.py#L13-L217)
- [dual_mamba_modules.py:167-200](file://layers/dual_mamba_modules.py#L167-L200)
- [samba_simple.py:102-200](file://layers/samba_simple.py#L102-L200)

**章节来源**
- [run.py:18-200](file://run.py#L18-L200)
- [AdaNSMamba.py:55-230](file://model/AdaNSMamba.py#L55-L230)

## 性能考虑
- 设备与兼容：入口脚本在最前初始化Mamba兼容层，并设置MPS内存水位；Apple Silicon需开启MPS回退环境变量
- 学习率调度：脚本统一使用余弦退火调度；可根据数据集规模与通道数量适当调整学习率
- 批大小与内存：通道数较多的数据集（如Traffic: 862）应降低batch size以适配显存
- 训练轮数与早停：默认训练轮数与早停耐心适中，可根据验证指标收敛情况调整
- 模型复杂度：d_model、e_layers、d_ff与d_state1影响计算与显存占用，建议从较小规模开始试验

**章节来源**
- [run.py:1-10](file://run.py#L1-L10)
- [run.py:139-140](file://run.py#L139-L140)
- [weather.sh:35-37](file://scripts/AdaNSMamba/weather.sh#L35-L37)
- [ETTh1.sh:36-37](file://scripts/AdaNSMamba/ETTh1.sh#L36-L37)
- [ETTh2.sh:35-36](file://scripts/AdaNSMamba/ETTh2.sh#L35-L36)
- [ETTm1.sh:35-36](file://scripts/AdaNSMamba/ETTm1.sh#L35-L36)
- [ETTm2.sh:35-36](file://scripts/AdaNSMamba/ETTm2.sh#L35-L36)
- [ECL.sh:35-36](file://scripts/AdaNSMamba/ECL.sh#L35-L36)
- [Exchange.sh:35-36](file://scripts/AdaNSMamba/Exchange.sh#L35-L36)
- [Solar.sh:35-36](file://scripts/AdaNSMamba/Solar.sh#L35-L36)
- [Traffic.sh:35-36](file://scripts/AdaNSMamba/Traffic.sh#L35-L36)

## 故障排除指南
- Apple Silicon运行异常：确保设置MPS回退环境变量；检查MPS内存水位配置
- NaN或Inf：模型内部对频域归一化后的NaN进行填充；若仍出现，检查输入数据质量与频率稳定性度量计算
- 显存不足：降低batch size、减少d_model或e_layers、缩短序列长度或预测长度
- 学习率不收敛：尝试不同的学习率与调度策略；对于通道极多的数据集，适当降低学习率

**章节来源**
- [run.py:1-10](file://run.py#L1-L10)
- [run.py:139-140](file://run.py#L139-L140)
- [AdaNSMamba.py:158-163](file://model/AdaNSMamba.py#L158-L163)

## 结论
AdaNSMamba通过引入频率稳定性归一化与通道自适应仿射，增强了对非平稳时间序列的建模能力。配合Patch嵌入与轻量Mamba块，可在多数据集上取得良好效果。建议从较小规模与较短预测长度起步，逐步扩大模型容量与预测跨度，并结合数据集特性调整学习率与批大小。

## 附录

### AdaNSMamba训练脚本与参数配置要点
- 通用参数
  - 模型名称：AdaNSMamba
  - 数据集：custom或具体数据集标识（如ETTh1、ETTh2、ETTm1、ETTm2、ECL、Exchange、Solar、Traffic、weather）
  - features：M（多变量预测多变量）
  - seq_len：输入序列长度（常用96）
  - label_len：解码器起始token长度（常用48）
  - pred_len：预测长度（96/192/336/720）
  - e_layers：Mamba层数（常用2）
  - d_model/d_ff：模型维度与中间维度（根据通道数与资源调整）
  - d_state1：Mamba状态维度（常用16）
  - patch_len/stride：Patch长度与步长（常用16/8）
  - batch_size：依据通道数与显存选择
  - learning_rate：依据数据集调整
  - train_epochs：训练轮数
  - patience：早停耐心
  - lradj：学习率调度（推荐cosine）
  - use_gpu与gpu：设备选择
- 数据集特例
  - Weather：通道数21，常用d_model=512，batch_size=8
  - ETTh1/ETTh2/ETTm1/ETTm2：通道数7，常用d_model=128，batch_size=128
  - ECL：通道数321，常用d_model=512，batch_size=16
  - Exchange：通道数8，常用d_model=128，batch_size=32
  - Solar：通道数137，常用d_model=512，batch_size=16
  - Traffic：通道数862，常用d_model=512，batch_size=8

**章节来源**
- [weather.sh:10-41](file://scripts/AdaNSMamba/weather.sh#L10-L41)
- [ETTh1.sh:10-42](file://scripts/AdaNSMamba/ETTh1.sh#L10-L42)
- [ETTh2.sh:10-41](file://scripts/AdaNSMamba/ETTh2.sh#L10-L41)
- [ETTm1.sh:10-41](file://scripts/AdaNSMamba/ETTm1.sh#L10-L41)
- [ETTm2.sh:10-41](file://scripts/AdaNSMamba/ETTm2.sh#L10-L41)
- [ECL.sh:10-41](file://scripts/AdaNSMamba/ECL.sh#L10-L41)
- [Exchange.sh:10-41](file://scripts/AdaNSMamba/Exchange.sh#L10-L41)
- [Solar.sh:10-41](file://scripts/AdaNSMamba/Solar.sh#L10-L41)
- [Traffic.sh:10-41](file://scripts/AdaNSMamba/Traffic.sh#L10-L41)

### AdaNSMamba与标准SAMBA模型的参数差异与使用场景
- 参数差异
  - AdaNSMamba新增：use_adaptive_cn（通道自适应）、temperature（ACN注意力温度）、d_state1（Mamba状态维度）、patch_len/stride（Patch配置）
  - SAMBA通常使用标准Mamba块与常规归一化路径，AdaNSMamba引入频率稳定性与通道自适应以提升非平稳序列建模能力
- 使用场景
  - 非平稳时间序列：AdaNSMamba更适合具有显著频率变化与通道相关性的序列
  - 多通道高维数据：当通道数较大且存在强相关性时，通道自适应仿射有助于提升泛化
  - 频域特征重要：当频率域信息对预测至关重要时，频率稳定性归一化可增强模型表现

**章节来源**
- [AdaNSMamba.py:74-81](file://model/AdaNSMamba.py#L74-L81)
- [adansmamba_modules.py:156-175](file://layers/adansmamba_modules.py#L156-L175)

### 实验设计与参数调优建议
- 实验设计
  - 固定seq_len=96，分别测试pred_len∈{96,192,336,720}
  - 以e_layers=2为基准，逐步增加d_model与d_ff观察性能与显存变化
  - 在通道数较多的数据集上优先尝试较小batch size与较低学习率
- 参数调优
  - 学习率：从1e-4起步，若收敛慢可降至5e-5或更小
  - d_model：从128/256起步，逐步提升至512，直至显存受限
  - d_state1：保持16作为默认，必要时尝试8或32
  - use_adaptive_cn：默认True，若通道间相关性弱可尝试False
  - use_act：默认False，若需要更强非线性可开启

**章节来源**
- [weather.sh:23-41](file://scripts/AdaNSMamba/weather.sh#L23-L41)
- [ETTh1.sh:24-42](file://scripts/AdaNSMamba/ETTh1.sh#L24-L42)
- [ETTh2.sh:24-41](file://scripts/AdaNSMamba/ETTh2.sh#L24-L41)
- [ETTm1.sh:24-41](file://scripts/AdaNSMamba/ETTm1.sh#L24-L41)
- [ETTm2.sh:24-41](file://scripts/AdaNSMamba/ETTm2.sh#L24-L41)
- [ECL.sh:24-41](file://scripts/AdaNSMamba/ECL.sh#L24-L41)
- [Exchange.sh:24-41](file://scripts/AdaNSMamba/Exchange.sh#L24-L41)
- [Solar.sh:24-41](file://scripts/AdaNSMamba/Solar.sh#L24-L41)
- [Traffic.sh:24-41](file://scripts/AdaNSMamba/Traffic.sh#L24-L41)

### 脚本执行与结果分析
- 执行步骤
  - 在终端中运行对应数据集的.sh脚本（如scripts/AdaNSMamba/weather.sh）
  - run.py会解析参数并创建实验记录，自动保存日志与模型检查点
- 结果分析
  - 查看logs/AdaNSMamba目录下的日志文件，关注训练损失与验证指标
  - 检查checkpoints与results目录中的模型权重与预测结果
  - 对比不同pred_len下的指标，评估模型的长期预测能力

**章节来源**
- [run.py:149-158](file://run.py#L149-L158)
- [run.py:164-200](file://run.py#L164-L200)