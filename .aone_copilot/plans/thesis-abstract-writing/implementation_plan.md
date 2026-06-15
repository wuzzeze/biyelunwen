### thesis-abstract-writing ###
为论文撰写中英文摘要，中文约500字、英文约200-300词，遵循东南大学格式规范和学术摘要写作标准。


# 论文中英文摘要撰写

## 调研结论

### 1. 东南大学格式要求

| 项目 | 要求 |
|------|------|
| 中文摘要字数 | 约 **500字左右** |
| 英文摘要字数 | 约 **200~300词** |
| 中英文对应 | 二者应**基本对应** |
| 内容要求 | 研究目的、研究方法、成果和结论，突出**新见解** |
| 关键词 | 3~8个 |
| LaTeX 环境 | `\begin{abstract}{关键词}` / `\begin{englishabstract}{Keywords}` |
| 英文论文称谓 | 使用 **"This thesis"**，严禁使用 "This paper" |

### 2. 摘要行文结构（基于调研总结）

中英文摘要均采用**四段式结构**：

| 段落 | 内容 | 占比 |
|------|------|------|
| **第一段：背景与问题** | 多变量时间序列分析的重要性 + 现有方法的四大挑战 | ~20% |
| **第二段：TSSM 方法** | 双分支并行架构 + TDE/SSE 核心模块 + 实验亮点 | ~30% |
| **第三段：FSSM-AD 方法** | 频域分片 + 能量感知通道融合 + 双域异常评分 + 实验亮点 | ~30% |
| **第四段：系统 + 结论** | 分析系统设计要点 + 总结贡献 | ~20% |

### 3. 关键术语中英文对照

> [!IMPORTANT]
> 以下术语必须在中英文摘要中保持一致，英文翻译必须准确。

| 中文 | 英文 |
|------|------|
| 多变量时间序列 | multivariate time series |
| 时间序列预测 | time series forecasting |
| 异常检测 | anomaly detection |
| 状态空间模型 | state space model (SSM) |
| 选择性状态空间模型 | selective state space model |
| 时频状态空间模型 | Temporal-Spectral State Space Model (TSSM) |
| 频域感知状态空间异常检测模型 | Frequency-aware State Space Model for Anomaly Detection (FSSM-AD) |
| 时间分解编码器 | Temporal Decomposition Encoder (TDE) |
| 频谱相似度编码器 | Spectral Similarity Encoder (SSE) |
| 频域分片 | frequency patching |
| 能量感知通道融合 | energy-aware channel fusion |
| 双域异常评分 | dual-domain anomaly scoring |
| 门控融合机制 | gated fusion mechanism |
| 马氏距离 | Mahalanobis distance |
| 快速傅里叶变换 | Fast Fourier Transform (FFT) |
| 序列分解 | series decomposition |
| 预测驱动的异常检测 | prediction-driven anomaly detection |
| 跨变量依赖 | cross-variate dependency |
| 非平稳性 | non-stationarity |

### 4. 英文摘要写作规范

> [!WARNING]
> 以下是英文摘要中必须避免的常见错误：

**术语规范**：
- 使用 "This thesis" 而非 "This paper"
- "state space model" 不要写成 "state-space model"（两种均可，但全文需统一）
- "multivariate" 不要写成 "multi-variate"
- "anomaly detection" 不要写成 "anomalies detection"
- "time series" 作形容词时不加连字符（"time series forecasting"），但 "long-term" 需要连字符

**语法规范**：
- 使用一般现在时描述方法和结论（"We propose...", "The model achieves..."）
- 使用一般过去时描述具体实验（"Experiments were conducted on..."）
- 主语一致性：全文统一使用 "we" 或 "this thesis"，不要混用
- 避免悬垂修饰语（dangling modifiers）

**风格规范**：
- 避免过度使用被动语态，适当使用 "we" 作主语
- 数字表达：10以下用英文拼写（seven datasets），10以上用数字（11 baselines）
- 缩写首次出现时给出全称：State Space Model (SSM)

### 5. 参考论文摘要写作模式

从 Mamba、MambaTS、TSMamba、DUET、SDE 等论文摘要中总结的共性模式：

```
[1-2句] 领域背景 + 现有方法的成就
[1-2句] 现有方法的局限/挑战（用 however/but 转折）
[1句]   提出本文方案（To address these challenges, we propose...）
[3-5句] 方法的关键技术点（逐一列举核心创新）
[1-2句] 实验结果（Extensive experiments on ... demonstrate that...）
```

**常用句式**：
- "Despite significant progress, existing methods still suffer from..."
- "To address these limitations, this thesis proposes..."
- "Specifically, we design/introduce... to capture/model..."
- "Extensive experiments on ... benchmark datasets demonstrate that..."
- "The proposed method achieves state-of-the-art performance on..."

## Proposed Changes

### [MODIFY] [abstract.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/abstract.tex)

替换模板内容，撰写完整的中英文摘要。

#### 中文摘要（约500字）

**第一段（背景与问题，~100字）**：
- 多变量时间序列数据广泛存在于金融、气象、工业等领域
- 时间序列预测和异常检测是两个核心任务
- 现有方法面临的挑战：时间/变量维度依赖纠缠、非平稳性、跨变量建模粗粒度、频域信息利用不足

**第二段（TSSM 方法，~150字）**：
- 提出 TSSM，采用双分支并行架构解耦时间/变量维度建模
- TDE：序列分解 + 门控融合 + Mamba 长程建模
- SSE：频域马氏距离 + Gumbel-Softmax 稀疏聚合
- 实验：7个基准数据集，在 Weather 等数据集上取得最优性能

**第三段（FSSM-AD 方法，~150字）**：
- 提出 FSSM-AD，将频域建模和 SSM 拓展至异常检测
- 频域分片 + Fourier-KAN 频带级建模
- 能量感知通道融合 + 门控锐化温度
- 双域异常评分：时域重构误差 + 频域能量偏差
- 实验：5个基准数据集，全部取得最优 F1 分数

**第四段（系统 + 结论，~100字）**：
- 设计并实现多变量时间序列分析系统
- 前后端分离架构，工厂模式管理9种模型
- 总结本文贡献

**关键词**：多变量时间序列；状态空间模型；时间序列预测；异常检测；频域建模；序列分解

#### 英文摘要（约200-300词）

与中文摘要基本对应，采用相同的四段结构。

**关键词**：multivariate time series; state space model; time series forecasting; anomaly detection; frequency-domain modeling; series decomposition

## Verification Plan

### Automated Tests
- 中文摘要字数统计（目标：~500字）
- 英文摘要词数统计（目标：200-300词）
- 检查英文摘要中是否有 "This paper"（应为 "This thesis"）
- 检查术语一致性

### Manual Verification
- 用户审阅中英文摘要内容的准确性
- 用户确认关键词选择
- xelatex 编译验证


updateAtTime: 2026/4/16 15:46:53

planId: 46b26567-666a-4f13-82d3-a72d2873734b