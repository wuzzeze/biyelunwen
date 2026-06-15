### chapter4-adansmamba-thesis ###
为毕业论文第四章（AdaNSMamba 方法）做全面准备，包括：数据集训练优先级排序、论文调研、模型结构梳理、LaTeX 写作准备等。


# 毕业论文第四章（AdaNSMamba）写作准备

本计划涵盖第四章写作所需的全部准备工作：数据集训练优先级、模型结构深度理解、相关论文调研、参考毕业论文学习、LaTeX 模板准备。

## Proposed Changes

### 数据集训练优先级推荐

根据你的 Mac M2 性能，按**训练速度从快到慢**排序：

| 优先级 | 数据集 | 行数 | 变量数 | d_model | batch | 预估每 epoch 时间 | 4 个 pred_len 总时间 | 脚本路径 |
|--------|--------|------|--------|---------|-------|-------------------|---------------------|----------|
| **1** | **ETTh2** | 17,421 | 7 | 128 | 128 | ~3 min | ~2 小时 | `scripts/AdaNSMamba/ETTh2.sh` |
| **2** | **ETTh1** | 17,421 | 7 | 128 | 128 | ~3 min | ~2 小时 | `scripts/AdaNSMamba/ETTh1.sh` |
| **3** | **ETTm2** | 69,681 | 7 | 128 | 128 | ~10 min | ~7 小时 | `scripts/AdaNSMamba/ETTm2.sh` |
| **4** | ETTm1 | 69,681 | 7 | 128 | 128 | ~12 min | ~8 小时 | **已完成** |
| **5** | Weather | 52,697 | 21 | **512** | **8** | ~30+ min | ~20+ 小时 | `scripts/AdaNSMamba/weather.sh` |
| ~~6~~ | ~~Electricity~~ | 26,305 | 321 | - | - | - | 内存可能不足 | 不建议跑 |
| ~~7~~ | ~~Traffic~~ | 17,545 | 862 | - | - | - | 内存肯定不足 | 不建议跑 |

> [!IMPORTANT]
> **推荐训练顺序**：ETTh2 → ETTh1 → ETTm2。这三个加上已完成的 ETTm1，共 4 个 ETT 数据集，足够支撑论文实验。Weather 可选，Electricity/Traffic 不建议在 Mac 上跑。

> [!TIP]
> ETTh1/ETTh2 数据量仅为 ETTm1 的 1/4，训练速度最快，建议优先跑。可以同时挂一个训练，另一边做论文写作准备。

---

### 模型结构深度理解

AdaNSMamba 的完整架构已在上一轮对话中梳理清楚，涉及以下文件：

- [AdaNSMamba.py](file:///Users/wuziao/PycharmProjects/SAMBA/model/AdaNSMamba.py) — 主模型文件
- [adansmamba_modules.py](file:///Users/wuziao/PycharmProjects/SAMBA/layers/adansmamba_modules.py) — FrequencyStabilityNorm + ChannelAdaptiveAffine
- [dual_mamba_modules.py](file:///Users/wuziao/PycharmProjects/SAMBA/layers/dual_mamba_modules.py) — PatchEmbedding + FlattenHead（共用）
- [mixer_seq_simple.py](file:///Users/wuziao/PycharmProjects/SAMBA/layers/mixer_seq_simple.py) — Mamba Block 创建

**模型数据流**（写论文时的核心描述）：
```
输入 x [B, L, N]
  → RevIN（去均值/方差）
  → FrequencyStabilityNorm（FFT → 可学习频域加权 → IFFT）
  → PatchEmbedding（切片 + 线性投影）
  → 位置编码 + Dropout
  → Mamba Layers × e_layers（SSM 序列建模）
  → ChannelAdaptiveAffine（通道间余弦相似度注意力 → 自适应仿射）
  → FlattenHead（展平 + 两层 MLP）
  → RevIN 反归一化
  → 输出 ŷ [B, pred_len, N]
```

**两个核心创新模块**：
1. **FrequencyStabilityNorm**（来源：FredNormer, arXiv 2410.01860）
   - 频率稳定性度量 S(k) = μ(A(k)) / σ(A(k))
   - 可学习加权：F'_r = F_r ⊙ (S × W_r + B_r)
   - 独立学习率（lr × 0.1）

2. **ChannelAdaptiveAffine**（来源：ChannelNormalization, ICML 2025）
   - ACN 模式：通道间余弦相似度 → Softmax 注意力 → 加权平均仿射参数
   - 全局权重调制

---

### 论文调研

#### 核心来源论文（必读，papers 目录已有）

| 论文 | 文件路径 | 与 AdaNSMamba 的关系 |
|------|----------|---------------------|
| **FredNormer** | `papers/FredNormer.pdf` | FrequencyStabilityNorm 的理论来源 |
| **ChannelNormalization** | `papers/ChannelNormalization.pdf` | ChannelAdaptiveAffine 的理论来源 |
| **SDE** | `papers/SDE.pdf` | Mamba 骨干网络的参考 |
| **DUET** | `papers/DUET.pdf` | 第三章 TSSM 的来源，对比基线 |

#### 非平稳性相关论文（需通过 skill 搜索补充）

需要搜索的关键词：
- "non-stationary time series forecasting"
- "frequency domain normalization time series"
- "adaptive normalization time series"
- "RevIN reversible instance normalization"

> [!NOTE]
> 需要通过 `tbstars-scholar-paper-search` skill 搜索以下论文，获取其在 ETT/Weather 等数据集上的实验结果，筛选出结果不如 AdaNSMamba 的论文作为对比基线：
> - Non-stationary Transformers (NeurIPS 2022) — 非平稳 Transformer
> - RevIN (ICLR 2022) — 可逆实例归一化
> - FEDformer (ICML 2022) — 频率增强分解 Transformer
> - Dish-TS (AAAI 2023) — 分布偏移感知
> - SAN (NeurIPS 2023) — 切片自适应归一化

#### papers 目录中可能相关的论文

| 论文 | 文件路径 | 可能的关联 |
|------|----------|-----------|
| FreDN | `papers/FreDN.pdf` | 频率分解网络，频域方法对比 |
| DecompNet | `papers/DecompNet.pdf` | 分解网络，对比方法 |
| EMAformer | `papers/EMAformer.pdf` | 全局稳定性增强 |
| CFPT | `papers/CFPT.pdf` | 跨频率预测 |
| iTransformer | `papers/iTransformer.pdf` | 经典基线 |
| TIMEMIXER++ | `papers/TIMEMIXER++.pdf` | 经典基线 |
| OLinear | `papers/OLinear.pdf` | 轻量级基线 |

---

### 参考毕业论文学习

thesis 目录下共 10 篇东南大学硕士论文，需要重点学习第四章的写作模式：

| 论文 | 文件路径 |
|------|----------|
| 异构数据驱动的无监督三维模型分类方法研究_李颖 | `thesis/异构数据驱动的无监督三维模型分类方法研究_李颖.pdf` |
| 基于Transformer的小样本语义分割方法研究_施新宇 | `thesis/基于Transformer的小样本语义分割方法研究_施新宇.pdf` |
| 基于对比学习和注意力机制的图像篡改检测与定位技术研究_程昊 | `thesis/基于对比学习和注意力机制的图像篡改检测与定位技术研究_程昊.pdf` |
| 基于Transformer的图像配准方法研究_陈嘉顺 | `thesis/基于Transformer的图像配准方法研究_陈嘉顺.pdf` |
| 面向视频的人体动作质量评估系统的设计与实现_熊伟 | `thesis/面向视频的人体动作质量评估系统的设计与实现_熊伟.pdf` |
| 标签分布与时空注意力感知的视频动作质量评估_徐天宇 | `thesis/标签分布与时空注意力感知的视频动作质量评估_徐天宇.pdf` |
| 基于深度学习的视频文本多模态内容分析_黎张子康 | `thesis/基于深度学习的视频文本多模态内容分析_黎张子康.pdf` |
| 基于RGB和事件混合双目相机的深度估计方法研究_朱玉媛 | `thesis/基于RGB和事件混合双目相机的深度估计方法研究_朱玉媛.pdf` |
| 基于神经网络的场景文本检测的技术研究_马浩宇 | `thesis/基于神经网络的场景文本检测的技术研究_马浩宇.pdf` |
| 基于双目RGB相机的深度估计方法研究_胡昱 | `thesis/基于双目RGB相机的深度估计方法研究_胡昱.pdf` |

> [!NOTE]
> 根据 TSSM_THESIS_CONTEXT.md 的总结，第四章（方法二）的典型结构为：
> - 4.1 研究动机（指出 TSSM 的局限 → 引出 AdaNSMamba）
> - 4.2 方法介绍（整体架构 + 按模块分 subsection）
> - 4.3 实验与分析（实验设置 + 对比实验 + 消融实验 + 可视化）
> - 4.4 本章小结

---

### LaTeX 模板准备

#### 当前状态
- **模板**：SEUThesisLatexTemplate-master，基于 seumasterthesis 类
- **编译器**：XeLaTeX
- **编译流程**：`xelatex → bibtex → makeindex → xelatex × 2`
- **chapter4.tex 当前内容**：模板使用说明（浮动体、表格、算法、公式等），需要**完全替换**为 AdaNSMamba 方法章节
- **reference.bib**：已有 TSSM 相关引用，需要补充 FredNormer、ChannelNormalization 等引用

#### 需要准备的 LaTeX 资源
1. **chapter4.tex**：完全重写为 AdaNSMamba 方法章节
2. **reference.bib**：补充新引用条目
3. **figures/content/**：准备 AdaNSMamba 架构图、模块图、实验结果可视化图
4. **实验结果表格**：整理 DualMamba 基线 + AdaNSMamba 结果的对比表

---

### 已有实验结果汇总

#### AdaNSMamba 最新结果（第五轮优化后）

| 数据集 | pred_len | MSE | MAE | 日期 |
|--------|----------|-----|-----|------|
| ETTm1 | 96 | **0.3387** | 0.3750 | 2026-03-24 |
| ETTm1 | 192 | **0.3805** | 0.3982 | 2026-03-24 |
| ETTm1 | 336 | **0.4157** | 0.4204 | 2026-03-24 |
| ETTm1 | 720 | **0.4721** | 0.4539 | 2026-03-24 |

#### DualMamba 基线（对比用）

| 数据集 | pred_len | MSE | MAE |
|--------|----------|-----|-----|
| ETTm1 | 96 | 0.3259 | 0.3677 |
| ETTm1 | 192 | 0.3722 | 0.3950 |
| ETTm1 | 336 | 0.3971 | 0.4125 |
| ETTm1 | 720 | 0.4734 | 0.4514 |
| ETTm2 | 96 | 0.1807 | 0.2673 |
| ETTm2 | 192 | 0.2509 | 0.3143 |
| ETTm2 | 336 | 0.3144 | 0.3554 |
| ETTm2 | 720 | 0.4107 | 0.4126 |
| ETTh1 | 96 | 0.3989 | 0.4107 |
| ETTh1 | 192 | 0.4529 | 0.4408 |
| ETTh1 | 336 | 0.4883 | 0.4620 |
| ETTh1 | 720 | 0.5398 | 0.5048 |
| ETTh2 | 96 | 0.2941 | 0.3491 |
| ETTh2 | 192 | 0.3777 | 0.3987 |
| ETTh2 | 336 | 0.4160 | 0.4270 |
| Weather | 96 | 0.1672 | 0.2153 |
| Weather | 192 | 0.2111 | 0.2555 |
| Weather | 336 | 0.2689 | 0.2971 |

## Verification Plan

### Automated Tests
- 训练完成后检查 `logs/AdaNSMamba/` 下的日志文件，确认 MSE/MAE 结果
- 检查 `result_long_term_forecast.txt` 中的最终结果记录

### Manual Verification
- 用户手动运行训练脚本：`bash scripts/AdaNSMamba/ETTh2.sh`
- 用户手动编译 LaTeX：在 SEUThesisLatexTemplate-master 目录下运行 `xelatex main.tex`
- 用户审阅第四章初稿内容


updateAtTime: 2026/3/25 11:49:24

planId: 7cef958c-ba0d-4310-a4fe-80a2cf28fbb2