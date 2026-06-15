# SAMBA模型

<cite>
**本文引用的文件列表**
- [model/SAMBA.py](file://model/SAMBA.py)
- [layers/samba_simple.py](file://layers/samba_simple.py)
- [layers/mixer_seq_simple.py](file://layers/mixer_seq_simple.py)
- [layers/RevIN.py](file://layers/RevIN.py)
- [experiments/exp_long_term_forecasting.py](file://experiments/exp_long_term_forecasting.py)
- [run.py](file://run.py)
- [scripts/SAMBA/weather.sh](file://scripts/SAMBA/weather.sh)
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
本文件面向SAMBA（Spatial-Aware Mamba for Multivariate time series forecasting）模型，系统阐述其双编码器架构（时间维度与变量维度）、补丁嵌入、位置编码策略、特征融合与预测头设计，并给出训练配置、推理流程与参数调优建议。同时解释RevIN归一化的作用与实现细节，帮助初学者建立概念理解，为专家提供实现细节与性能优化建议。

## 项目结构
SAMBA位于仓库根目录，核心代码分布在以下模块：
- 模型定义：model/SAMBA.py
- Samba基础层：layers/samba_simple.py
- 编码器构建与Mamba块：layers/mixer_seq_simple.py
- 归一化：layers/RevIN.py
- 训练与评估：experiments/exp_long_term_forecasting.py
- 启动脚本与参数：run.py
- 示例训练脚本：scripts/SAMBA/weather.sh

```mermaid
graph TB
A["run.py<br/>启动入口"] --> B["experiments/exp_long_term_forecasting.py<br/>训练/验证/测试循环"]
B --> C["model/SAMBA.py<br/>模型定义与前向逻辑"]
C --> D["layers/mixer_seq_simple.py<br/>Mamba块与MixerModel"]
D --> E["layers/samba_simple.py<br/>Samba层实现"]
C --> F["layers/RevIN.py<br/>反归一化"]
```

图表来源
- [run.py:18-223](file://run.py#L18-L223)
- [experiments/exp_long_term_forecasting.py:19-200](file://experiments/exp_long_term_forecasting.py#L19-L200)
- [model/SAMBA.py:69-191](file://model/SAMBA.py#L69-L191)
- [layers/mixer_seq_simple.py:95-293](file://layers/mixer_seq_simple.py#L95-L293)
- [layers/samba_simple.py:102-369](file://layers/samba_simple.py#L102-L369)
- [layers/RevIN.py:6-64](file://layers/RevIN.py#L6-L64)

章节来源
- [run.py:18-223](file://run.py#L18-L223)
- [experiments/exp_long_term_forecasting.py:19-200](file://experiments/exp_long_term_forecasting.py#L19-L200)
- [model/SAMBA.py:69-191](file://model/SAMBA.py#L69-L191)
- [layers/mixer_seq_simple.py:95-293](file://layers/mixer_seq_simple.py#L95-L293)
- [layers/samba_simple.py:102-369](file://layers/samba_simple.py#L102-L369)
- [layers/RevIN.py:6-64](file://layers/RevIN.py#L6-L64)

## 核心组件
- 双编码器设计
  - 时间编码器：沿时间维度对补丁序列进行建模，使用Samba块堆叠。
  - 变量编码器：沿变量维度对补丁序列进行建模，使用Samba块堆叠。
- 补丁嵌入与位置编码
  - 通过线性映射将补丁长度映射到d_model，随后叠加位置编码。
- 特征融合
  - 当两个编码器均启用时，将两路特征在通道维拼接并通过轻量MLP融合；否则直接使用单一编码器输出。
- 预测头
  - 将编码器输出展平并通过MLP映射到目标长度，支持按变量独立或共享头。
- RevIN归一化
  - 训练阶段对输入进行标准化，推理阶段进行反归一化，提升多变量时间序列建模稳定性。

章节来源
- [model/SAMBA.py:69-191](file://model/SAMBA.py#L69-L191)
- [layers/mixer_seq_simple.py:95-155](file://layers/mixer_seq_simple.py#L95-L155)
- [layers/samba_simple.py:102-369](file://layers/samba_simple.py#L102-L369)
- [layers/RevIN.py:6-64](file://layers/RevIN.py#L6-L64)

## 架构总览
SAMBA采用“双编码器 + 补丁嵌入 + 位置编码 + 特征融合 + 预测头”的流水线式结构。输入多变量时间序列被切分为补丁，分别在时间与变量两个维度上进行编码，最终融合并预测未来窗口。

```mermaid
sequenceDiagram
participant U as "用户"
participant R as "run.py"
participant E as "Exp_Long_Term_Forecast"
participant M as "SAMBA.Model"
participant ENC_T as "时间编码器"
participant ENC_V as "变量编码器"
participant HEAD as "预测头"
participant REVIN as "RevIN"
U->>R : 启动训练/测试
R->>E : 初始化实验
E->>M : 构建模型
E->>E : 准备数据加载器
loop 训练批次
E->>M : forward(x_enc, x_mark_enc, x_dec, x_mark_dec)
M->>REVIN : 标准化
M->>M : 补丁切分与线性嵌入
M->>ENC_T : 沿时间维度编码
M->>ENC_V : 沿变量维度编码
M->>M : 特征融合与展平
M->>HEAD : 预测头映射
M->>REVIN : 反归一化
E-->>U : 计算损失与指标
end
```

图表来源
- [run.py:18-223](file://run.py#L18-L223)
- [experiments/exp_long_term_forecasting.py:85-200](file://experiments/exp_long_term_forecasting.py#L85-L200)
- [model/SAMBA.py:133-189](file://model/SAMBA.py#L133-L189)
- [layers/RevIN.py:21-63](file://layers/RevIN.py#L21-L63)

## 详细组件分析

### 模型主体：SAMBA.Model
- 关键属性
  - 补丁参数：patch_len、stride、patch_num
  - 嵌入与位置编码：W_P、W_pos
  - 双编码器：encoder_time（e_layers层）、encoder_var（d_layers层）
  - 特征融合与预测头：ff（轻量MLP）、head（FlattenHead）
- 前向流程
  - RevIN标准化
  - 补丁切分与线性嵌入
  - 时间编码器与变量编码器分别处理
  - 特征融合（若两者均启用则拼接+MLP）
  - 预测头展平与线性映射
  - RevIN反归一化

```mermaid
flowchart TD
Start(["输入 x_enc"]) --> Normalize["RevIN 标准化"]
Normalize --> Unfold["补丁切分 unfold"]
Unfold --> Embed["线性嵌入 W_P"]
Embed --> ReshapeT["重排为 (b*c) x l x d"]
ReshapeT --> PosT["叠加位置编码 W_pos"]
PosT --> EncT["时间编码器 e_layers"]
Embed --> ReshapeV["重排为 (b*l) x c x d"]
EncT --> Merge{"是否启用变量编码器？"}
Merge --> |是| EncV["变量编码器 d_layers"]
Merge --> |否| SkipV["跳过变量编码器"]
EncV --> Cat["拼接并轻量MLP融合"]
SkipV --> Cat
Cat --> Head["预测头展平+线性映射"]
Head --> Denorm["RevIN 反归一化"]
Denorm --> End(["输出 dec_out"])
```

图表来源
- [model/SAMBA.py:133-189](file://model/SAMBA.py#L133-L189)
- [layers/RevIN.py:21-63](file://layers/RevIN.py#L21-L63)

章节来源
- [model/SAMBA.py:69-191](file://model/SAMBA.py#L69-L191)

### Samba层（Samba）
- 结构要点
  - 输入投影：将d_model映射到2*d_inner
  - 1D卷积（因果）：对通道维度进行短程依赖建模
  - SSM选择性扫描：A、B、C、D参数与delta软激活
  - 输出投影：将d_inner映射回d_model
- 推理加速
  - 支持缓存状态（conv_state、ssm_state）与单步更新
- 参数与初始化
  - dt_proj权重与偏置的特殊初始化，保证delta范围与稳定性
  - A_log与D为可学习参数，保持在浮点精度

```mermaid
classDiagram
class Samba {
+int d_model
+int d_state
+int d_conv
+int expand
+int d_inner
+int dt_rank
+bool use_fast_path
+forward(hidden_states, inference_params)
+step(hidden_states, conv_state, ssm_state)
+allocate_inference_cache(...)
+_get_states_from_cache(...)
}
```

图表来源
- [layers/samba_simple.py:102-369](file://layers/samba_simple.py#L102-L369)

章节来源
- [layers/samba_simple.py:102-369](file://layers/samba_simple.py#L102-L369)

### 编码器构建与Mamba块（MixerModel/create_block）
- create_block
  - 将Samba封装为Block的mixer组件
  - 可配置d_intermediate作为MLP中间维度
- MixerModel
  - 多层Block堆叠，支持融合add+norm或分离norm
  - 提供推理缓存分配接口

```mermaid
classDiagram
class MixerModel {
+ModuleList layers
+forward(x, inference_params)
+allocate_inference_cache(...)
}
class create_block {
+call Samba(...)
+返回 Block(mixer=Samba, mlp=GatedMLP)
}
```

图表来源
- [layers/mixer_seq_simple.py:95-293](file://layers/mixer_seq_simple.py#L95-L293)

章节来源
- [layers/mixer_seq_simple.py:95-293](file://layers/mixer_seq_simple.py#L95-L293)

### 位置编码策略
- 支持多种策略：uniform、normal、zeros、zero、lin1d、exp1d、lin2d、exp2d、sincos等
- 默认使用可学习的W_pos，形状为[patch_num, d_model]，叠加到嵌入后

章节来源
- [model/SAMBA.py:8-33](file://model/SAMBA.py#L8-L33)

### 预测头设计（FlattenHead）
- 支持按变量独立头与共享头两种模式
- 将编码器输出展平后通过线性层映射到pred_len

章节来源
- [model/SAMBA.py:34-67](file://model/SAMBA.py#L34-L67)

### RevIN归一化
- 标准化：减去均值并除以标准差
- 反归一化：乘以标准差并加上均值
- 支持仿射参数与“减去最后一步”的变体

章节来源
- [layers/RevIN.py:6-64](file://layers/RevIN.py#L6-L64)

## 依赖关系分析
- 模型依赖
  - SAMBA.Model依赖MixerModel与Samba层
  - MixerModel通过create_block将Samba包装为Block
- 数据与训练
  - run.py解析参数并驱动实验
  - Exp_Long_Term_Forecast负责数据加载、优化器、学习率调度与训练循环

```mermaid
graph LR
SAMBA["SAMBA.Model"] --> MIXER["MixerModel"]
MIXER --> BLOCK["Block"]
BLOCK --> SAMBA_LAYER["Samba"]
SAMBA --> HEAD["FlattenHead"]
SAMBA --> REVIN["RevIN"]
RUN["run.py"] --> EXP["Exp_Long_Term_Forecast"]
EXP --> SAMBA
```

图表来源
- [model/SAMBA.py:69-191](file://model/SAMBA.py#L69-L191)
- [layers/mixer_seq_simple.py:95-293](file://layers/mixer_seq_simple.py#L95-L293)
- [layers/samba_simple.py:102-369](file://layers/samba_simple.py#L102-L369)
- [layers/RevIN.py:6-64](file://layers/RevIN.py#L6-L64)
- [run.py:18-223](file://run.py#L18-L223)
- [experiments/exp_long_term_forecasting.py:19-200](file://experiments/exp_long_term_forecasting.py#L19-L200)

章节来源
- [model/SAMBA.py:69-191](file://model/SAMBA.py#L69-L191)
- [layers/mixer_seq_simple.py:95-293](file://layers/mixer_seq_simple.py#L95-L293)
- [layers/samba_simple.py:102-369](file://layers/samba_simple.py#L102-L369)
- [layers/RevIN.py:6-64](file://layers/RevIN.py#L6-L64)
- [run.py:18-223](file://run.py#L18-L223)
- [experiments/exp_long_term_forecasting.py:19-200](file://experiments/exp_long_term_forecasting.py#L19-L200)

## 性能考量
- 计算复杂度
  - 补丁数量与层数呈线性关系；SSM层复杂度与序列长度和状态维数相关
- 内存优化
  - 使用推理缓存（conv_state、ssm_state）减少重复计算
  - AMP混合精度训练可降低显存占用
- 位置编码
  - 可学习位置编码通常效果稳定；若追求绝对位置敏感可尝试sincos等策略
- 融合策略
  - 拼接+MLP融合在多变量场景下有效，但会增加参数量；可按需启用变量编码器

[本节为通用性能讨论，无需具体文件引用]

## 故障排查指南
- RevIN相关
  - 若出现数值不稳定，检查均值/方差计算与eps设置
  - 确认训练与推理阶段的mode一致
- Samba层
  - 若报错涉及selective_scan或triton核，确认环境与依赖安装
  - 单步推理时确保传入正确的inference_params与缓存
- 训练稳定性
  - 学习率过大或批次过小可能导致震荡；可尝试OneCycleLR或Warmup
  - AMP训练时注意缩放器的使用

章节来源
- [layers/RevIN.py:21-63](file://layers/RevIN.py#L21-L63)
- [layers/samba_simple.py:191-369](file://layers/samba_simple.py#L191-L369)
- [experiments/exp_long_term_forecasting.py:85-200](file://experiments/exp_long_term_forecasting.py#L85-L200)

## 结论
SAMBA通过双编码器设计与补丁嵌入，实现了对多变量时间序列在时间与变量两个维度上的联合建模。结合RevIN归一化与轻量特征融合，模型在长序列预测任务上具备良好的泛化能力。实践中可通过调节编码器层数、补丁参数与融合策略来平衡性能与效率。

[本节为总结性内容，无需具体文件引用]

## 附录

### 训练配置与使用示例
- 启动训练
  - 使用脚本：bash ./scripts/SAMBA/weather.sh
  - 或直接运行：python run.py --is_training 1 --model SAMBA ...
- 关键参数
  - seq_len、pred_len：输入与预测长度
  - enc_in、dec_in、c_out：变量数
  - d_model、e_layers、d_layers：模型维度与编码器层数
  - patch_len、stride：补丁长度与步长
  - dropout、head_dropout：正则化强度
  - revin、affine、subtract_last：RevIN选项
  - use_amp：AMP混合精度
- 示例脚本路径
  - [scripts/SAMBA/weather.sh:1-82](file://scripts/SAMBA/weather.sh#L1-L82)
  - [run.py:24-138](file://run.py#L24-L138)

章节来源
- [scripts/SAMBA/weather.sh:1-82](file://scripts/SAMBA/weather.sh#L1-L82)
- [run.py:24-138](file://run.py#L24-L138)

### 推理流程
- 数据准备：构造x_enc、x_mark_enc、x_dec、x_mark_dec
- 前向：model(x_enc, x_mark_enc, x_dec, x_mark_dec)
- 截断：取[-pred_len:]作为最终预测

章节来源
- [experiments/exp_long_term_forecasting.py:134-174](file://experiments/exp_long_term_forecasting.py#L134-L174)
- [model/SAMBA.py:187-189](file://model/SAMBA.py#L187-L189)

### 参数调优建议
- 变量维度
  - e_layers与d_layers：时间编码器与变量编码器的深度，影响建模能力与速度
  - d_model：特征维度，越大表达能力越强但计算成本更高
- 补丁策略
  - patch_len与stride：影响感受野与计算量；较长patch有助于捕捉长期依赖
- 正则化
  - dropout与head_dropout：缓解过拟合
- 归一化
  - RevIN开启可提升多变量稳定性；仿射参数与subtract_last可根据数据特性调整

章节来源
- [model/SAMBA.py:73-131](file://model/SAMBA.py#L73-L131)
- [experiments/exp_long_term_forecasting.py:85-200](file://experiments/exp_long_term_forecasting.py#L85-L200)