# ETT小时数据集

<cite>
**本文引用的文件**
- [data_loader.py](file://data_provider/data_loader.py)
- [data_factory.py](file://data_provider/data_factory.py)
- [run.py](file://run.py)
- [CN/data_loader.py](file://CN/data_provider/data_loader.py)
- [CN/data_factory.py](file://CN/data_provider/data_factory.py)
- [CN/run.py](file://CN/run.py)
- [ETTh1.sh](file://CN/scripts/TSMixer/CN/ETTh1.sh)
- [ETTh2.sh](file://CN/scripts/TSMixer/CN/ETTh2.sh)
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
本文档系统性解析ETT_hour小时级时间序列数据集在代码库中的实现与使用方式，重点覆盖以下内容：
- Dataset_ETT_hour类的实现原理与ETTh1/ETTh2两个子数据集的加载机制
- 小时级别时间序列的处理流程：数据分割策略、训练/验证/测试划分、序列长度配置与时间戳处理
- 数据预处理流程：标准化、时间特征编码与数据归一化
- 使用示例：如何加载ETT小时数据集、配置参数与处理数据格式
- 常见问题与性能优化建议

## 项目结构
围绕ETT_hour数据集的关键文件组织如下：
- 数据加载与工厂模块
  - data_provider/data_loader.py：定义Dataset_ETT_hour等数据集类
  - data_provider/data_factory.py：根据命令行参数选择具体数据集并构造DataLoader
- 训练入口与参数传递
  - run.py：统一的训练入口，负责解析参数并将数据集参数传入工厂
- CN分支下的对应实现
  - CN/data_provider/data_loader.py、CN/data_provider/data_factory.py、CN/run.py：与CN分支相关的ETT_hour实现与入口
- 示例脚本
  - CN/scripts/TSMixer/CN/ETTh1.sh、CN/scripts/TSMixer/CN/ETTh2.sh：演示ETTh1/ETTh2的典型训练脚本

```mermaid
graph TB
subgraph "数据提供层"
DL["data_loader.py<br/>定义Dataset_ETT_hour等"]
DF["data_factory.py<br/>按参数选择数据集并构建DataLoader"]
end
subgraph "训练入口"
RUN["run.py<br/>解析参数并调用实验流程"]
CN_RUN["CN/run.py<br/>CN分支入口"]
end
subgraph "示例脚本"
SH1["ETTh1.sh<br/>ETTh1训练示例"]
SH2["ETTh2.sh<br/>ETTh2训练示例"]
end
RUN --> DF
CN_RUN --> DF
DF --> DL
SH1 --> RUN
SH2 --> RUN
```

**图表来源**
- [data_loader.py:13-99](file://data_provider/data_loader.py#L13-L99)
- [data_factory.py:1-54](file://data_provider/data_factory.py#L1-L54)
- [run.py:24-46](file://run.py#L24-L46)
- [CN/run.py:23-32](file://CN/run.py#L23-L32)
- [ETTh1.sh:6-26](file://CN/scripts/TSMixer/CN/ETTh1.sh#L6-L26)
- [ETTh2.sh:6-25](file://CN/scripts/TSMixer/CN/ETTh2.sh#L6-L25)

**章节来源**
- [data_loader.py:13-99](file://data_provider/data_loader.py#L13-L99)
- [data_factory.py:1-54](file://data_provider/data_factory.py#L1-L54)
- [run.py:24-46](file://run.py#L24-L46)
- [CN/run.py:23-32](file://CN/run.py#L23-L32)
- [ETTh1.sh:6-26](file://CN/scripts/TSMixer/CN/ETTh1.sh#L6-L26)
- [ETTh2.sh:6-25](file://CN/scripts/TSMixer/CN/ETTh2.sh#L6-L25)

## 核心组件
- Dataset_ETT_hour：小时级ETT数据集的核心实现，支持ETTh1与ETTh2两个子数据集共享同一类定义
- data_provider.data_factory.data_provider：根据命令行参数动态选择数据集类型，并构造DataLoader
- 训练入口run.py：解析超参并将数据相关参数传递给data_provider

关键职责与行为：
- 加载CSV数据，按时间切片划分训练/验证/测试区间
- 可选标准化与时间特征编码
- 提供序列化的输入输出样本，包含观测序列与时间标记

**章节来源**
- [data_loader.py:13-99](file://data_provider/data_loader.py#L13-L99)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [run.py:24-46](file://run.py#L24-L46)

## 架构总览
ETT_hour数据集的调用链路如下：

```mermaid
sequenceDiagram
participant User as "用户"
participant Script as "ETTh1/ETTh2脚本"
participant Run as "run.py"
participant Factory as "data_factory.data_provider"
participant Loader as "Dataset_ETT_hour"
participant Pandas as "pandas/numpy"
participant Sklearn as "StandardScaler"
User->>Script : 执行训练脚本
Script->>Run : 传入参数(--data, --root_path, --data_path, --seq_len, ...)
Run->>Factory : 解析参数并调用工厂
Factory->>Loader : 实例化Dataset_ETT_hour(ETTh1或ETTh2)
Loader->>Pandas : 读取CSV并解析时间列
alt 需要标准化
Loader->>Sklearn : fit(train_data)并transform全量数据
end
Factory-->>Run : 返回DataLoader
Run-->>User : 进入训练/测试流程
```

**图表来源**
- [ETTh1.sh:6-26](file://CN/scripts/TSMixer/CN/ETTh1.sh#L6-L26)
- [ETTh2.sh:6-25](file://CN/scripts/TSMixer/CN/ETTh2.sh#L6-L25)
- [run.py:24-46](file://run.py#L24-L46)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [data_loader.py:42-79](file://data_provider/data_loader.py#L42-L79)

## 详细组件分析

### Dataset_ETT_hour类详解
- 初始化参数
  - root_path：数据根目录
  - data_path：CSV文件名（如ETTh1.csv或ETTh2.csv）
  - features：'M'/'MS'多变量预测多变量，'S'单变量预测单变量
  - target：目标变量列名（仅在S/MS任务下生效）
  - scale：是否进行标准化
  - timeenc：时间特征编码方式（0为手工特征，1为函数编码）
  - freq：频率字符串，用于时间特征编码
  - size：[seq_len, label_len, pred_len]序列长度配置
- 数据划分策略
  - 训练集：前12×30×24个样本
  - 验证集：中间4×30×24个样本
  - 测试集：后8×30×24个样本
- 时间特征编码
  - timeenc=0：提取month/day/weekday/hour等手工特征
  - timeenc=1：使用工具函数生成周期性时间特征
- 标准化
  - 仅对训练集拟合StandardScaler，然后对全量数据做transform
- 序列采样
  - 每次返回(seq_x, seq_y, seq_x_mark, seq_y_mark)，其中seq_x为输入序列，seq_y为标签/预测范围拼接后的序列，mark为时间特征

```mermaid
classDiagram
class Dataset_ETT_hour {
+int seq_len
+int label_len
+int pred_len
+bool scale
+int timeenc
+string freq
+StandardScaler scaler
+__init__(root_path, flag, size, features, data_path, target, scale, timeenc, freq)
+__read_data__()
+__getitem__(index)
+__len__()
+inverse_transform(data)
}
```

**图表来源**
- [data_loader.py:13-99](file://data_provider/data_loader.py#L13-L99)

**章节来源**
- [data_loader.py:13-99](file://data_provider/data_loader.py#L13-L99)

### 数据加载与工厂装配
- data_provider.data_factory.data_provider
  - 根据args.data映射到Dataset_ETT_hour（ETTh1/ETTh2共享）
  - 根据任务状态设置DataLoader的shuffle、drop_last与batch_size
  - 将seq_len/label_len/pred_len/features/target/freq/timeenc等参数透传给数据集

```mermaid
flowchart TD
A["接收命令行参数"] --> B{"任务类型"}
B --> |test| C["shuffle=False, drop_last=True, batch_size=1"]
B --> |train/valid| D["shuffle=True, drop_last=True, batch_size=args.batch_size"]
B --> |pred| E["shuffle=False, drop_last=False, batch_size=1"]
C --> F["实例化数据集并构造DataLoader"]
D --> F
E --> F
```

**图表来源**
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)

**章节来源**
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)

### 训练入口与参数传递
- run.py
  - 解析基础参数：--data/--root_path/--data_path/--features/--target/--freq/--seq_len/--label_len/--pred_len等
  - 将参数传入实验流程，实验内部再调用data_provider完成数据集装配

**章节来源**
- [run.py:24-46](file://run.py#L24-L46)

### ETTh1与ETTh2的加载机制
- 在工厂中，ETTh1与ETTh2均映射到Dataset_ETT_hour，因此二者共享同一套数据读取与预处理逻辑
- 区别在于通过--data_path指定不同的CSV文件（ETTh1.csv vs ETTh2.csv），从而加载不同子数据集

**章节来源**
- [CN/data_factory.py:6-13](file://CN/data_provider/data_factory.py#L6-L13)
- [CN/run.py:23-32](file://CN/run.py#L23-L32)

## 依赖关系分析
- 组件耦合
  - run.py依赖data_factory，后者依赖data_loader
  - Dataset_ETT_hour依赖pandas/numpy进行数据读取与数组操作，依赖sklearn.StandardScaler进行标准化
- 外部依赖
  - pandas/numpy：数据结构与数值计算
  - scikit-learn：标准化
  - utils.timefeatures：周期性时间特征生成（当timeenc=1时）

```mermaid
graph LR
RUN["run.py"] --> DF["data_factory.data_provider"]
DF --> DL["Dataset_ETT_hour"]
DL --> PD["pandas/numpy"]
DL --> SK["sklearn.StandardScaler"]
```

**图表来源**
- [run.py:24-46](file://run.py#L24-L46)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [data_loader.py:42-79](file://data_provider/data_loader.py#L42-L79)

**章节来源**
- [run.py:24-46](file://run.py#L24-L46)
- [data_factory.py:16-53](file://data_provider/data_factory.py#L16-L53)
- [data_loader.py:42-79](file://data_provider/data_loader.py#L42-L79)

## 性能考量
- 数据规模与内存
  - ETT_hour数据量较大（数万条小时级样本），建议合理设置batch_size与num_workers以平衡吞吐与显存占用
- 标准化开销
  - 标准化仅在训练集上拟合一次，随后对全量数据transform，避免数据泄漏
- 时间特征编码
  - timeenc=1会额外生成周期性特征矩阵，注意其转置与内存占用
- I/O与缓存
  - CSV读取与转换为NumPy数组存在I/O成本，建议确保数据文件路径正确且可快速访问

[本节为通用性能建议，不直接分析具体文件]

## 故障排查指南
- 数据路径错误
  - 症状：找不到CSV文件或读取失败
  - 排查：确认--root_path与--data_path组合指向正确文件；CN分支默认根路径为./dataset/ETT-small/
- 划分边界异常
  - 症状：索引越界或序列长度不匹配
  - 排查：检查seq_len/label_len/pred_len与数据长度的关系；确认训练/验证/测试边界计算无误
- 标准化逆变换
  - 症状：反变换结果异常
  - 排查：确保inverse_transform仅在scale=True时使用，并与训练阶段保持一致
- 时间特征维度不匹配
  - 症状：模型输入维度与时间标记不一致
  - 排查：确认features与timeenc设置；手工编码时需保证特征列数量与模型期望一致

**章节来源**
- [data_loader.py:13-99](file://data_provider/data_loader.py#L13-L99)

## 结论
ETT_hour小时级数据集通过Dataset_ETT_hour统一实现，ETTh1与ETTh2共享同一套数据加载与预处理逻辑，差异仅体现在CSV文件选择。该实现提供了灵活的序列长度配置、标准化与时间特征编码选项，并通过data_factory与训练入口清晰地串联了参数传递与数据装配流程。结合合理的参数设置与性能优化策略，可在长序列预测任务中取得稳定效果。

[本节为总结性内容，不直接分析具体文件]

## 附录

### 使用示例（基于脚本与入口）
- 加载ETTh1小时数据
  - 步骤：执行ETTh1.sh，设置--data ETTh1、--data_path ETTh1.csv、--root_path ./dataset/ETT-small/
  - 参考脚本路径：CN/scripts/TSMixer/CN/ETTh1.sh
- 加载ETTh2小时数据
  - 步骤：执行ETTh2.sh，设置--data ETTh2、--data_path ETTh2.csv、--root_path ./dataset/ETT-small/
  - 参考脚本路径：CN/scripts/TSMixer/CN/ETTh2.sh
- 参数要点
  - --features：M/MS多变量预测多变量，S单变量预测单变量
  - --target：目标变量列名（S/MS任务）
  - --freq：时间特征编码频率（如h）
  - --seq_len/--label_len/--pred_len：序列长度配置

**章节来源**
- [ETTh1.sh:6-26](file://CN/scripts/TSMixer/CN/ETTh1.sh#L6-L26)
- [ETTh2.sh:6-25](file://CN/scripts/TSMixer/CN/ETTh2.sh#L6-L25)
- [CN/run.py:23-32](file://CN/run.py#L23-L32)