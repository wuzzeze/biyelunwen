# DualMamba模型

<cite>
**本文引用的文件**
- [DualMamba.py](file://model/DualMamba.py)
- [dual_mamba_modules.py](file://layers/dual_mamba_modules.py)
- [mixer_seq_simple.py](file://layers/mixer_seq_simple.py)
- [run.py](file://run.py)
- [exp_long_term_forecasting.py](file://experiments/exp_long_term_forecasting.py)
- [data_factory.py](file://data_provider/data_factory.py)
- [weather.sh](file://scripts/DualMamba/weather.sh)
- [SAMBA.py](file://model/SAMBA.py)
</cite>

## 目录
1. [引言](#引言)
2. [项目结构](#项目结构)
3. [核心组件](#核心组件)
4. [架构总览](#架构总览)
5. [详细组件分析](#详细组件分析)
6. [依赖关系分析](#依赖关系分析)
7. [性能考量](#性能考量)
8. [故障排查指南](#故障排查指南)
9. [结论](#结论)
10. [附录](#附录)

## 引言
DualMamba 是一个双分支并行架构的时间序列预测模型，旨在同时从“时间维度”和“变量维度”挖掘互补特征，并通过门控融合机制实现动态权重分配与信息互补。该模型由两条并行路径组成：
- TDE（Temporal Decomposition Encoder，时间分解编码器）：从时间序列内部的顺序依赖与趋势-季节性结构中提取特征；
- SSE（Spectral Similarity Encoder，频谱相似度编码器）：基于频域相似度度量，在变量之间进行跨变量信息聚合。

模型整体流程包括：输入归一化、双分支并行编码、门控融合、展平预测头以及反归一化输出。本文将系统阐述其模块化设计、分支权重分配与特征互补机制，并提供使用示例、对比分析与性能优化建议。

## 项目结构
本仓库围绕“模型-层-实验-脚本-数据”的组织方式展开，与 DualMamba 相关的关键目录与文件如下：
- model/DualMamba.py：DualMamba 主模型定义与前向流程
- layers/dual_mamba_modules.py：DualMamba 的核心子模块（TDE、SSE、PatchEmbedding、FlattenHead 等）
- layers/mixer_seq_simple.py：Mamba 块构建与堆叠（Samba 实现）
- experiments/exp_long_term_forecasting.py：长期预测实验框架（训练/验证/测试）
- data_provider/data_factory.py：数据集工厂与 DataLoader 构造
- scripts/DualMamba/weather.sh：DualMamba 在 Weather 数据集上的训练脚本
- run.py：统一入口，解析参数并调度实验
- model/SAMBA.py：单分支 Mamba 对比基线（便于理解双分支差异）

```mermaid
graph TB
subgraph "模型"
DM["DualMamba.py<br/>主模型"]
TDE["dual_mamba_modules.py<br/>TemporalDecompositionEncoder"]
SSE["dual_mamba_modules.py<br/>SpectralSimilarityEncoder"]
HEAD["dual_mamba_modules.py<br/>FlattenHead"]
end
subgraph "基础层"
MMB["mixer_seq_simple.py<br/>create_block / MixerModel"]
end
subgraph "实验与运行"
RUN["run.py<br/>参数解析/日志"]
EXP["exp_long_term_forecasting.py<br/>训练/验证/测试"]
DATA["data_factory.py<br/>数据工厂"]
SH["scripts/DualMamba/weather.sh<br/>训练脚本"]
end
DM --> TDE
DM --> SSE
DM --> HEAD
TDE --> MMB
SSE --> MMB
RUN --> EXP
EXP --> DATA
SH --> RUN
```

**图表来源**
- [DualMamba.py:1-199](file://model/DualMamba.py#L1-L199)
- [dual_mamba_modules.py:1-384](file://layers/dual_mamba_modules.py#L1-L384)
- [mixer_seq_simple.py:95-293](file://layers/mixer_seq_simple.py#L95-L293)
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:19-200](file://experiments/exp_long_term_forecasting.py#L19-L200)
- [data_factory.py:16-54](file://data_provider/data_factory.py#L16-L54)
- [weather.sh:1-43](file://scripts/DualMamba/weather.sh#L1-L43)

**章节来源**
- [DualMamba.py:1-199](file://model/DualMamba.py#L1-L199)
- [dual_mamba_modules.py:1-384](file://layers/dual_mamba_modules.py#L1-L384)
- [mixer_seq_simple.py:95-293](file://layers/mixer_seq_simple.py#L95-L293)
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:19-200](file://experiments/exp_long_term_forecasting.py#L19-L200)
- [data_factory.py:16-54](file://data_provider/data_factory.py#L16-L54)
- [weather.sh:1-43](file://scripts/DualMamba/weather.sh#L1-L43)

## 核心组件
- 双分支编码器
  - TDE：对时间序列进行趋势-季节性分解，分别嵌入为 Patch 后经 Mamba 堆叠，再以门控融合趋势与季节性表示。
  - SSE：在变量维度上计算频谱相似度（基于 FFT 与马氏距离），通过软聚合进行跨变量信息融合，随后同样经 Mamba 堆叠。
- 特征融合与预测头
  - 当仅启用 TDE 或 SSE 时，直接使用对应分支输出；
  - 当双分支均启用时，采用门控融合（拼接后经 Sigmoid 投影得到权重，再加权融合），随后经 GELU 与 Dropout 的投影层，最后通过 FlattenHead 将通道与 Patch 展平并映射到预测窗口。
- 归一化与反归一化
  - 使用 RevIN（可学习均值与方差）进行输入归一化，预测后再按相同统计量反归一化，提升数值稳定性与泛化能力。

**章节来源**
- [DualMamba.py:39-118](file://model/DualMamba.py#L39-L118)
- [dual_mamba_modules.py:221-310](file://layers/dual_mamba_modules.py#L221-L310)
- [dual_mamba_modules.py:312-384](file://layers/dual_mamba_modules.py#L312-L384)
- [dual_mamba_modules.py:198-219](file://layers/dual_mamba_modules.py#L198-L219)

## 架构总览
DualMamba 的整体数据流如下：
- 输入 x_enc ∈ [B, L, N] 经 RevIN 归一化；
- 双分支并行执行：
  - TDE：趋势-季节性分解 → Patch 嵌入 → Mamba 层 → 门控融合趋势/季节性；
  - SSE：变量相似度计算 → 软聚合 → Patch 嵌入 → Mamba 层；
- 分支融合：当 e_layers>0 且 d_layers>0 时，拼接两分支特征，经门控投影得到动态权重，再经融合投影；否则直接使用非零分支；
- 展平预测头：将通道与 Patch 维度展平并通过 MLP 映射到预测长度；
- 反归一化输出。

```mermaid
sequenceDiagram
participant U as "用户"
participant R as "run.py"
participant E as "Exp_Long_Term_Forecast"
participant M as "DualMamba.Model"
participant T as "TDE"
participant S as "SSE"
participant F as "融合/Head"
U->>R : 传入参数与配置
R->>E : 初始化实验
E->>M : 构建模型实例
U->>E : 训练/测试数据
E->>M : forward(x_enc, x_mark_enc, x_dec, x_mark_dec)
M->>M : RevIN 归一化
par 双分支并行
M->>T : TDE(x_enc)
T-->>M : enc_out_time
M->>S : SSE(x_enc)
S-->>M : enc_out_var
end
M->>M : 门控融合或选择分支
M->>F : FlattenHead(enc_out)
F-->>M : dec_out
M->>M : 反归一化
M-->>E : 预测结果 [B, pred_len, N]
```

**图表来源**
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:85-200](file://experiments/exp_long_term_forecasting.py#L85-L200)
- [DualMamba.py:119-199](file://model/DualMamba.py#L119-L199)
- [dual_mamba_modules.py:221-384](file://layers/dual_mamba_modules.py#L221-L384)

## 详细组件分析

### TDE（时间分解编码器）
- 功能：将时间序列分解为趋势与季节性两部分，分别进行 Patch 嵌入与 Mamba 建模，最后以门控融合趋势与季节性表示。
- 关键点：
  - 使用滑动平均与序列分解模块提取趋势与季节性；
  - 为趋势与季节性分别建立 PatchEmbedding；
  - 通过门控（Sigmoid）融合两路表示；
  - 位置编码与 Dropout 提升稳定性。

```mermaid
flowchart TD
Start(["输入 x[B,L,N]"]) --> Decomp["趋势-季节性分解"]
Decomp --> Perm1["重排至 [B,N,L]"]
Perm1 --> PatchS["季节性 PatchEmbedding"]
Perm1 --> PatchT["趋势 PatchEmbedding"]
PatchS --> Gate["门控融合(Concat+Sigmoid)"]
PatchT --> Gate
Gate --> PosDrop["添加位置编码与 Dropout"]
PosDrop --> Mamba["Mamba 层堆叠"]
Mamba --> OutT["输出 enc_out_time[B,N,P,d_model]"]
```

**图表来源**
- [dual_mamba_modules.py:221-310](file://layers/dual_mamba_modules.py#L221-L310)

**章节来源**
- [dual_mamba_modules.py:221-310](file://layers/dual_mamba_modules.py#L221-L310)

### SSE（频谱相似度编码器）
- 功能：在变量维度上计算频谱相似度（FFT + 马氏距离 + Softmax），通过软聚合进行跨变量信息融合，再进行 Patch 嵌入与 Mamba 建模。
- 关键点：
  - 频谱相似度模块在 CPU 上执行 FFT 并在设备上恢复张量；
  - 使用可学习的马氏距离参数矩阵；
  - 软聚合模块对相似度矩阵进行加权求和，并加入残差连接；
  - GumbelSoftmaxSampler 在训练/推理阶段均采用软采样策略。

```mermaid
flowchart TD
In(["输入 x[B,L,N]"]) --> Perm2["重排至 [B,N,L]"]
Perm2 --> FFT["FFT(rfft) + 归一化"]
FFT --> Dist["成对差异与马氏距离"]
Dist --> Sim["Softmax 得到相似度矩阵"]
Sim --> SoftAgg["软聚合: SoftMask·X"]
SoftAgg --> PatchEmb["PatchEmbedding"]
PatchEmb --> Mamba2["Mamba 层堆叠"]
Mamba2 --> OutS["输出 enc_out_var[B,N,P,d_model]"]
```

**图表来源**
- [dual_mamba_modules.py:312-384](file://layers/dual_mamba_modules.py#L312-L384)
- [dual_mamba_modules.py:61-112](file://layers/dual_mamba_modules.py#L61-L112)
- [dual_mamba_modules.py:135-165](file://layers/dual_mamba_modules.py#L135-L165)

**章节来源**
- [dual_mamba_modules.py:312-384](file://layers/dual_mamba_modules.py#L312-L384)
- [dual_mamba_modules.py:61-112](file://layers/dual_mamba_modules.py#L61-L112)
- [dual_mamba_modules.py:135-165](file://layers/dual_mamba_modules.py#L135-L165)

### 特征融合与预测头
- 融合策略：
  - 若仅启用 TDE 或 SSE，则直接使用对应分支输出；
  - 若双分支均启用，则先将两分支特征拼接，经门控投影得到权重，再进行加权融合，最后经 GELU 与 Dropout 的融合投影；
- 预测头：
  - 将通道与 Patch 维度展平，通过 MLP 映射到目标预测长度；
  - 输出形状为 [B, N, pred_len]，再转置为 [B, pred_len, N]。

```mermaid
flowchart TD
A["enc_out_time"] --> Cat["拼接"]
B["enc_out_var"] --> Cat
Cat --> GateProj["门控投影(Sigmoid)"]
GateProj --> Fuse["加权融合 + GELU/Dropout"]
Fuse --> Rearr["重排 [B,N,d_model,P]"]
Rearr --> Head["FlattenHead"]
Head --> Out["[B,N,pred_len] -> permute -> [B,pred_len,N]"]
```

**图表来源**
- [DualMamba.py:98-118](file://model/DualMamba.py#L98-L118)
- [DualMamba.py:158-181](file://model/DualMamba.py#L158-L181)
- [dual_mamba_modules.py:198-219](file://layers/dual_mamba_modules.py#L198-L219)

**章节来源**
- [DualMamba.py:98-118](file://model/DualMamba.py#L98-L118)
- [DualMamba.py:158-181](file://model/DualMamba.py#L158-L181)
- [dual_mamba_modules.py:198-219](file://layers/dual_mamba_modules.py#L198-L219)

### Mamba 块与堆叠
- DualMamba 使用自定义的 Samba 块（通过 create_block 创建），并在 TDE 与 SSE 中分别堆叠若干层；
- 每层包含 Mixer（Samba）与 GatedMLP，并支持可选的 LayerNorm/RMSNorm 与残差融合；
- 通过参数 d_state 控制 SSM 的状态维度，d_intermediate 控制中间维度。

```mermaid
classDiagram
class MixerModel {
+layers : ModuleList
+norm_f
+forward(x)
}
class Block {
+mixer
+mlp
+forward(x, residual)
}
class Samba {
+forward(x)
}
class GatedMLP {
+forward(x)
}
MixerModel --> Block : "包含多个"
Block --> Samba : "Mixer实现"
Block --> GatedMLP : "MLP实现"
```

**图表来源**
- [mixer_seq_simple.py:193-293](file://layers/mixer_seq_simple.py#L193-L293)
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)

**章节来源**
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)
- [mixer_seq_simple.py:193-293](file://layers/mixer_seq_simple.py#L193-L293)

### 单分支 Mamba 对比（SAMBA）
- SAMBA 作为单分支基线，分别沿时间维度与变量维度进行 Mamba 建模，并通过拼接与 MLP 进行融合；
- 与 DualMamba 的区别在于：SAMBA 的融合策略为直接拼接后线性变换，而 DualMamba 使用门控机制动态分配分支权重；
- 两者均采用 RevIN 归一化与反归一化，预测头结构类似。

**章节来源**
- [SAMBA.py:69-191](file://model/SAMBA.py#L69-L191)
- [DualMamba.py:98-118](file://model/DualMamba.py#L98-L118)

## 依赖关系分析
- 模型依赖关系
  - DualMamba 主模型依赖 dual_mamba_modules 中的 TDE、SSE、FlattenHead；
  - TDE 与 SSE 均依赖 mixer_seq_simple 中的 create_block 与 MixerModel；
  - 训练流程由 run.py 与 exp_long_term_forecasting.py 驱动，数据由 data_factory.py 提供；
  - 训练脚本 scripts/DualMamba/weather.sh 提供具体超参数配置示例。

```mermaid
graph LR
DM["DualMamba.py"] --> MOD["dual_mamba_modules.py"]
DM --> EXP["exp_long_term_forecasting.py"]
DM --> RUN["run.py"]
MOD --> MMB["mixer_seq_simple.py"]
EXP --> DATA["data_factory.py"]
SH["scripts/DualMamba/weather.sh"] --> RUN
```

**图表来源**
- [DualMamba.py:16-20](file://model/DualMamba.py#L16-L20)
- [dual_mamba_modules.py:245-256](file://layers/dual_mamba_modules.py#L245-L256)
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)
- [exp_long_term_forecasting.py:19-32](file://experiments/exp_long_term_forecasting.py#L19-L32)
- [data_factory.py:16-54](file://data_provider/data_factory.py#L16-L54)
- [weather.sh:13-42](file://scripts/DualMamba/weather.sh#L13-L42)

**章节来源**
- [DualMamba.py:16-20](file://model/DualMamba.py#L16-L20)
- [dual_mamba_modules.py:245-256](file://layers/dual_mamba_modules.py#L245-L256)
- [mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)
- [exp_long_term_forecasting.py:19-32](file://experiments/exp_long_term_forecasting.py#L19-L32)
- [data_factory.py:16-54](file://data_provider/data_factory.py#L16-L54)
- [weather.sh:13-42](file://scripts/DualMamba/weather.sh#L13-L42)

## 性能考量
- 计算复杂度
  - TDE：对趋势与季节性分别进行 Patch 嵌入与 Mamba 堆叠，复杂度近似为 O(B·N·P·d_model·L)，其中 P 为 Patch 数量；
  - SSE：频谱相似度计算涉及成对差异与矩阵乘法，复杂度约为 O(N^2·F)（F 为频域维度），随后软聚合与 Mamba 堆叠；
  - 融合与预测头：门控投影与 MLP 映射为线性复杂度。
- 内存使用
  - FFT 在 CPU 上执行并在设备上恢复，注意显存与主机内存的切换开销；
  - 门控融合与软聚合引入额外中间张量，可通过合理设置 d_model 与 num_patches 控制峰值内存。
- 训练策略
  - 使用 RevIN 提升数值稳定性；
  - Dropout 与 LayerNorm 提升泛化；
  - 学习率调度与早停策略有助于收敛与防过拟合；
  - 多 GPU 训练可显著缩短训练时间。

[本节为通用性能讨论，无需特定文件来源]

## 故障排查指南
- 归一化异常
  - 若出现 NaN，检查输入是否包含缺失值并使用 nan_to_num 进行处理；
  - 确保方差项加上足够小的 epsilon，避免除零。
- FFT 设备不兼容
  - 频谱相似度模块在 CPU 上执行 FFT，若设备不支持需确保张量迁移正确；
  - 注意 dtype 一致性（float32）。
- 融合分支为空
  - 当 e_layers=0 或 d_layers=0 时，应直接使用非零分支输出；
  - 确认分支开关逻辑与条件分支覆盖完整。
- 训练不稳定
  - 降低学习率、增加 Dropout、使用 RevIN；
  - 检查数据预处理与标签构造（dec_inp）是否一致。

**章节来源**
- [DualMamba.py:134-145](file://model/DualMamba.py#L134-L145)
- [dual_mamba_modules.py:79-84](file://layers/dual_mamba_modules.py#L79-L84)
- [dual_mamba_modules.py:108-111](file://layers/dual_mamba_modules.py#L108-L111)
- [exp_long_term_forecasting.py:42-83](file://experiments/exp_long_term_forecasting.py#L42-L83)

## 结论
DualMamba 通过双分支并行设计，分别从时间维度与变量维度捕获互补特征，并以门控融合实现动态权重分配与信息互补。相比单分支 Mamba（SAMBA），DualMamba 在复杂时间序列预测任务中具备更强的建模能力与泛化潜力。实践中，合理的分支层数、门控融合策略与训练配置是取得优异性能的关键。

[本节为总结性内容，无需特定文件来源]

## 附录

### 使用示例与最佳实践
- 双分支配置
  - e_layers：控制 TDE 的层数（>0 启用 TDE）；
  - d_layers：控制 SSE 的层数（>0 启用 SSE）；
  - 当 e_layers=0 且 d_layers>0 时，仅启用 SSE；当 e_layers>0 且 d_layers=0 时，仅启用 TDE。
- 特征融合实现
  - 双分支均启用时，采用门控融合（Sigmoid）与融合投影（GELU/Dropout）；
  - 单分支启用时，直接使用对应分支输出。
- 预测精度优化技巧
  - 使用 RevIN 归一化与反归一化；
  - 合理设置 d_model、d_state、dropout 与学习率；
  - 早停与学习率调度提升稳定性；
  - 多 GPU 训练加速收敛。

**章节来源**
- [DualMamba.py:39-118](file://model/DualMamba.py#L39-L118)
- [DualMamba.py:158-181](file://model/DualMamba.py#L158-L181)
- [exp_long_term_forecasting.py:85-200](file://experiments/exp_long_term_forecasting.py#L85-L200)

### 训练脚本与参数参考
- 训练脚本示例（Weather 数据集）
  - 包含 seq_len、pred_len、e_layers、d_layers、d_model、patch_len、stride、batch_size、learning_rate 等关键参数；
  - 支持 macOS MPS 回退环境变量设置。
- 参数解析与实验调度
  - run.py 负责解析命令行参数、设置日志、构建实验对象；
  - exp_long_term_forecasting.py 负责数据加载、训练循环、验证与测试。

**章节来源**
- [weather.sh:13-42](file://scripts/DualMamba/weather.sh#L13-L42)
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:19-32](file://experiments/exp_long_term_forecasting.py#L19-L32)