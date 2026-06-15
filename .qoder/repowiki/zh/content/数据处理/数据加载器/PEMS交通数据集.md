# PEMS交通数据集

<cite>
**本文档引用的文件**
- [data_loader.py](file://data_provider/data_loader.py)
- [data_factory.py](file://data_provider/data_factory.py)
- [run.py](file://run.py)
- [exp_long_term_forecasting.py](file://experiments/exp_long_term_forecasting.py)
- [PEMS03.sh](file://CN/scripts/RMLP/ACN/PEMS03.sh)
- [PEMS04.sh](file://CN/scripts/RMLP/ACN/PEMS04.sh)
- [PEMS08.sh](file://CN/scripts/RMLP/ACN/PEMS08.sh)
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
本文件系统性地解析PEMS交通流量数据集在本仓库中的实现与使用方式，重点围绕Dataset_PEMS类展开，涵盖以下内容：
- 不同PEMS变体（PEMS-BAY、PEMS03、PEMS04、PEMS07、PEMS08）的加载机制与数据组织方式
- 交通流量数据的特殊处理：多传感器数据融合、缺失值填充策略、数据标准化方法
- 数据集的分区逻辑：训练、验证、测试划分原则
- 使用示例：如何加载PEMS数据、配置参数、处理大规模交通数据
- 性能优化建议与内存管理策略

## 项目结构
与PEMS数据集相关的核心模块位于data_provider目录，通过工厂模式统一对外暴露数据集接口；训练流程由实验脚本驱动，参数通过命令行传入。

```mermaid
graph TB
subgraph "数据提供层"
DL["data_loader.py<br/>定义Dataset_PEMS等数据集类"]
DF["data_factory.py<br/>工厂函数data_provider封装数据加载"]
end
subgraph "训练执行层"
RUN["run.py<br/>命令行参数解析与日志配置"]
EXP["exp_long_term_forecasting.py<br/>长序列预测实验流程"]
end
subgraph "脚本层"
SH03["PEMS03.sh"]
SH04["PEMS04.sh"]
SH08["PEMS08.sh"]
end
RUN --> EXP
EXP --> DF
DF --> DL
SH03 --> RUN
SH04 --> RUN
SH08 --> RUN
```

**图表来源**
- [data_loader.py:289-355](file://data_provider/data_loader.py#L289-L355)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:30-32](file://experiments/exp_long_term_forecasting.py#L30-L32)
- [PEMS03.sh:1-97](file://CN/scripts/RMLP/ACN/PEMS03.sh#L1-L97)
- [PEMS04.sh:1-97](file://CN/scripts/RMLP/ACN/PEMS04.sh#L1-L97)
- [PEMS08.sh:1-97](file://CN/scripts/RMLP/ACN/PEMS08.sh#L1-L97)

**章节来源**
- [data_loader.py:289-355](file://data_provider/data_loader.py#L289-L355)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:30-32](file://experiments/exp_long_term_forecasting.py#L30-L32)

## 核心组件
- Dataset_PEMS：面向PEMS交通数据集的专用数据集类，负责从NPZ文件中读取数据、按比例切分训练/验证/测试集、进行缺失值填充与标准化，并生成滑动窗口样本。
- data_provider：工厂函数，根据命令行参数选择具体数据集类型并返回DataLoader实例。
- 实验流程：run.py解析参数，exp_long_term_forecasting.py组织训练/验证/测试循环，自动适配PEMS数据集的时间特征与标记形状。

关键特性与行为：
- 数据源：NPZ文件，键为"data"，形状通常为(N, C, 1)，其中N为时间步数，C为传感器数量（通道数）
- 分区策略：固定比例6:2:2（训练:验证:测试），按时间顺序切分
- 缺失值处理：先前向填充再后向填充，确保无NaN
- 标准化：对训练集拟合StandardScaler，随后对训练/验证/测试集应用相同变换
- 时间特征：PEMS数据集不使用额外时间标记，返回零向量占位

**章节来源**
- [data_loader.py:289-355](file://data_provider/data_loader.py#L289-L355)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [exp_long_term_forecasting.py:49-54](file://experiments/exp_long_term_forecasting.py#L49-L54)

## 架构总览
下图展示了从命令行到数据加载再到模型训练的整体流程。

```mermaid
sequenceDiagram
participant CLI as "命令行(run.py)"
participant EXP as "实验(exp_long_term_forecasting.py)"
participant FACT as "工厂(data_factory.py)"
participant DS as "数据集(Dataset_PEMS)"
participant NPZ as "NPZ文件"
CLI->>EXP : 解析参数并启动训练
EXP->>FACT : 调用data_provider(args, flag)
FACT->>DS : 初始化数据集(Dataset_PEMS)
DS->>NPZ : 加载npz文件并提取"data"键
DS->>DS : 按比例切分训练/验证/测试
DS->>DS : 填充缺失值并标准化
DS-->>FACT : 返回DataLoader
FACT-->>EXP : 返回DataLoader
EXP->>EXP : 进入训练/验证/测试循环
```

**图表来源**
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:30-32](file://experiments/exp_long_term_forecasting.py#L30-L32)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [data_loader.py:289-355](file://data_provider/data_loader.py#L289-L355)

## 详细组件分析

### Dataset_PEMS类实现原理
- 输入参数与初始化
  - 接收root_path、data_path、flag（train/val/test）、size（seq_len/label_len/pred_len）、features/target/scale/timeenc/freq等
  - 将flag映射为内部set_type（0/1/2），用于选择对应分区
- 数据读取与预处理
  - 从root_path+data_path定位NPZ文件，使用numpy加载，取"data"键并取第三个维度索引0，得到二维矩阵(N, C)
  - 固定比例切分：训练60%，验证20%，测试20%
  - 对选中分区数据进行StandardScaler拟合并变换
  - 使用前向填充与后向填充处理缺失值
- 序列生成
  - 依据seq_len、label_len、pred_len生成滑动窗口样本
  - PEMS数据集不使用时间标记，seq_x_mark与seq_y_mark均为零向量占位
- 反归一化
  - 提供inverse_transform方法以恢复原始尺度

```mermaid
classDiagram
class Dataset_PEMS {
+int seq_len
+int label_len
+int pred_len
+int set_type
+bool scale
+StandardScaler scaler
+__init__(root_path, flag, size, features, data_path, target, scale, timeenc, freq)
+__read_data__() void
+__getitem__(index) tuple
+__len__() int
+inverse_transform(data) ndarray
}
```

**图表来源**
- [data_loader.py:289-355](file://data_provider/data_loader.py#L289-L355)

**章节来源**
- [data_loader.py:289-355](file://data_provider/data_loader.py#L289-L355)

### 不同PEMS变体的加载机制
- PEMS-BAY：通过data_path指定为PEMS-BAY对应的NPZ文件名（如PEMS03.npz），其余参数保持一致
- PEMS03：enc_in=358，表示358个传感器通道
- PEMS04：enc_in=307，通道数不同
- PEMS08：enc_in=170，通道数最少
- PEMS07：在脚本中未直接出现，但遵循相同的加载与处理逻辑

```mermaid
flowchart TD
Start(["开始"]) --> LoadNPZ["加载NPZ文件<br/>键:data -> (N,C,1)"]
LoadNPZ --> Split["按6:2:2切分<br/>训练/验证/测试"]
Split --> Scale["对训练集拟合StandardScaler<br/>对各分区应用变换"]
Scale --> Fill["缺失值填充<br/>前向填充+后向填充"]
Fill --> Window["生成滑动窗口样本<br/>seq_len/label_len/pred_len"]
Window --> Return(["返回样本"])
```

**图表来源**
- [data_loader.py:313-351](file://data_provider/data_loader.py#L313-L351)

**章节来源**
- [PEMS03.sh:8-26](file://CN/scripts/RMLP/ACN/PEMS03.sh#L8-L26)
- [PEMS04.sh:8-26](file://CN/scripts/RMLP/ACN/PEMS04.sh#L8-L26)
- [PEMS08.sh:8-26](file://CN/scripts/RMLP/ACN/PEMS08.sh#L8-L26)

### 交通流量数据的特殊处理
- 多传感器数据融合
  - 读取的矩阵形状为(N, C, 1)，取第三维索引0后得到(N, C)，即每个时间步的C维观测向量
  - 该设计天然支持多传感器融合，无需额外聚合或插值
- 缺失值填充策略
  - 先向前填充，再向后填充，保证覆盖所有缺失区间
  - 填充范围为整个数据长度，避免越界
- 数据标准化方法
  - 仅对训练集拟合StandardScaler，随后对训练/验证/测试集应用同一变换
  - 保证训练与推理阶段的分布一致性

**章节来源**
- [data_loader.py:313-351](file://data_provider/data_loader.py#L313-L351)

### 数据集分区逻辑
- 划分原则
  - 固定比例：训练60%、验证20%、测试20%
  - 按时间顺序切分，避免未来信息泄露
- 分区选择
  - 通过flag映射到set_type（0/1/2），选择对应分区作为当前数据集
- 样本生成
  - 滑动窗口大小由seq_len/label_len/pred_len控制
  - PEMS数据集不使用时间标记，seq_x_mark与seq_y_mark为零向量

**章节来源**
- [data_loader.py:319-351](file://data_provider/data_loader.py#L319-L351)

### 使用示例
- 加载PEMS数据
  - 在命令行中指定--data PEMS与--data_path为对应NPZ文件（如PEMS03.npz/PEMS04.npz/PEMS08.npz）
  - 设置--root_path为数据根目录（如./dataset/PEMS/）
  - 配置--features M（多变量预测多变量）、--seq_len/--label_len/--pred_len等
- 参数配置要点
  - enc_in需与NPZ文件中的通道数一致（PEMS03:358、PEMS04:307、PEMS08:170）
  - scale默认开启，若关闭则跳过标准化步骤
  - timeenc/freq影响时间编码，PEMS数据集不使用时间标记
- 处理大规模交通数据
  - 通过--batch_size、--num_workers、--use_gpu/--use_multi_gpu调节吞吐
  - 使用--use_amp启用混合精度训练以提升速度并节省显存

```mermaid
sequenceDiagram
participant User as "用户"
participant Run as "run.py"
participant Exp as "exp_long_term_forecasting.py"
participant Factory as "data_factory.py"
participant PEMS as "Dataset_PEMS"
User->>Run : 传入--data PEMS --data_path *.npz ...
Run->>Exp : 启动实验
Exp->>Factory : data_provider(args, flag)
Factory->>PEMS : 初始化数据集
PEMS->>PEMS : 读取NPZ/切分/填充/标准化
PEMS-->>Factory : 返回DataLoader
Factory-->>Exp : 返回DataLoader
Exp->>Exp : 训练/验证/测试循环
```

**图表来源**
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:30-32](file://experiments/exp_long_term_forecasting.py#L30-L32)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [data_loader.py:289-355](file://data_provider/data_loader.py#L289-L355)

**章节来源**
- [run.py:138-223](file://run.py#L138-L223)
- [exp_long_term_forecasting.py:30-32](file://experiments/exp_long_term_forecasting.py#L30-L32)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [PEMS03.sh:5-26](file://CN/scripts/RMLP/ACN/PEMS03.sh#L5-L26)
- [PEMS04.sh:5-26](file://CN/scripts/RMLP/ACN/PEMS04.sh#L5-L26)
- [PEMS08.sh:5-26](file://CN/scripts/RMLP/ACN/PEMS08.sh#L5-L26)

## 依赖关系分析
- 组件耦合
  - 实验层依赖工厂层，工厂层依赖数据集层
  - Dataset_PEMS直接依赖numpy与sklearn的StandardScaler
- 外部依赖
  - numpy用于高效数值计算与NPZ文件读取
  - sklearn.preprocessing.StandardScaler用于标准化
  - PyTorch DataLoader用于批处理与并行加载

```mermaid
graph LR
EXP["exp_long_term_forecasting.py"] --> FACT["data_factory.py"]
FACT --> DLP["data_loader.py"]
DLP --> NPZ["NPZ文件"]
DLP --> SK["sklearn.preprocessing.StandardScaler"]
DLP --> PT["torch.utils.data.Dataset/DataLoader"]
```

**图表来源**
- [exp_long_term_forecasting.py:1-16](file://experiments/exp_long_term_forecasting.py#L1-L16)
- [data_factory.py:1-3](file://data_provider/data_factory.py#L1-L3)
- [data_loader.py:1-10](file://data_provider/data_loader.py#L1-L10)

**章节来源**
- [exp_long_term_forecasting.py:1-16](file://experiments/exp_long_term_forecasting.py#L1-L16)
- [data_factory.py:1-3](file://data_provider/data_factory.py#L1-L3)
- [data_loader.py:1-10](file://data_provider/data_loader.py#L1-L10)

## 性能考虑
- 内存管理
  - 优先使用NPZ格式存储，减少I/O开销
  - 标准化仅对训练集拟合，避免重复计算
  - DataLoader的num_workers可调高以提升并行度
- 训练加速
  - 启用混合精度训练（--use_amp）以降低显存占用并提升吞吐
  - 合理设置batch_size与学习率，避免GPU内存溢出
- 数据加载优化
  - 尽量使用单机多卡（--use_multi_gpu）并合理分配设备
  - 控制seq_len/pred_len，避免过长序列导致显存压力

[本节为通用性能建议，不直接分析特定文件，故无章节来源]

## 故障排除指南
- 数据路径错误
  - 确认--root_path与--data_path组合正确指向NPZ文件
- 通道数不匹配
  - enc_in需与NPZ文件通道数一致（PEMS03:358、PEMS04:307、PEMS08:170）
- 显存不足
  - 降低batch_size或启用--use_amp
  - 减小seq_len/pred_len
- 标准化问题
  - 若关闭scale，注意后续反归一化的兼容性
- 时间标记异常
  - PEMS数据集不使用时间标记，实验层已自动置空

**章节来源**
- [data_loader.py:313-351](file://data_provider/data_loader.py#L313-L351)
- [exp_long_term_forecasting.py:49-54](file://experiments/exp_long_term_forecasting.py#L49-L54)

## 结论
Dataset_PEMS提供了针对PEMS交通数据集的标准化加载与预处理流程，具备明确的分区策略、稳健的缺失值处理与标准化方法，并通过工厂模式与实验框架无缝集成。用户只需正确配置数据路径与模型超参，即可高效开展大规模交通流量预测任务。

[本节为总结性内容，不直接分析特定文件，故无章节来源]

## 附录
- 常用命令示例
  - PEMS03：--data PEMS --data_path PEMS03.npz --root_path ./dataset/PEMS/ --enc_in 358
  - PEMS04：--data PEMS --data_path PEMS04.npz --root_path ./dataset/PEMS/ --enc_in 307
  - PEMS08：--data PEMS --data_path PEMS08.npz --root_path ./dataset/PEMS/ --enc_in 170

**章节来源**
- [PEMS03.sh:8-26](file://CN/scripts/RMLP/ACN/PEMS03.sh#L8-L26)
- [PEMS04.sh:8-26](file://CN/scripts/RMLP/ACN/PEMS04.sh#L8-L26)
- [PEMS08.sh:8-26](file://CN/scripts/RMLP/ACN/PEMS08.sh#L8-L26)