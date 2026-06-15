
# 撰写第一章绪论

## Proposed Changes

### 第一章整体结构设计

基于对 10 篇东南大学硕士论文第一章的分析，以及对约 100 篇相关学术论文的调研，第一章采用标准四节式结构：

```
\chapter{绪论}
\label{chp:introduction}
├── 1.1 研究背景与意义 (\section{研究背景与意义})
│   - 时间序列数据的普遍性与重要性（工业、金融、医疗、气象等）
│   - 多变量时间序列分析的两大核心任务：预测 + 异常检测
│   - 深度学习驱动的技术变革
│   - 现有方法面临的核心挑战（引出研究动机）
│
├── 1.2 国内外研究现状 (\section{国内外研究现状})
│   ├── 1.2.1 多变量时间序列预测方法
│   │   - 基于 RNN/CNN 的早期方法（LSTNet, TCN, DeepAR 等）
│   │   - 基于 Transformer 的方法（Informer → Autoformer → PatchTST → iTransformer）
│   │   - 基于状态空间模型的方法（S4 → Mamba → SDE → TimeMachine 等）
│   │   - 频域与分解方法（FEDformer, FreTS, FITS, TimeMixer 等）
│   │   - 跨变量依赖建模（Crossformer, DUET, Channel-Independent vs Channel-Dependent 讨论）
│   │   - 现有方法的不足总结
│   │
│   ├── 1.2.2 多变量时间序列异常检测方法
│   │   - 基于重构的方法（USAD, OmniAnomaly, AnomalyTransformer 等）
│   │   - 基于预测的方法（LSTM-NDT, MTAD-GAT 等）
│   │   - 频域与混合方法（TFAD, CATCH, FKM-AD 等）
│   │   - 现有方法的不足总结
│   │
│   └── 1.2.3 现有研究的主要问题
│       - 问题一：时间维度与变量维度依赖的纠缠
│       - 问题二：时间序列非平稳性与多模式耦合
│       - 问题三：跨变量建模的粗粒度
│       - 问题四：异常检测中频域信息利用不足
│
├── 1.3 本文研究内容 (\section{本文研究内容})
│   - 研究内容一：TSSM（第三章）——双分支并行架构 + TDE + SSE
│   - 研究内容二：FSSM-AD（第四章）——频域分片 + 能量感知通道融合 + 双域异常评分
│   - 总结本文的主要贡献
│
└── 1.4 论文结构安排 (\section{论文结构安排})
    - 第一章：绪论
    - 第二章：相关工作与理论基础
    - 第三章：TSSM 预测方法
    - 第四章：FSSM-AD 异常检测方法
    - 第五章：总结与展望
```

---

### 文献引用规划

#### 需要新增的 BibTeX 条目（约 40-50 条）

**时间序列预测经典方法：**
- `hochreiter1997lstm` — LSTM (1997)
- `cho2014gru` — GRU (2014)
- `lai2018lstnet` — LSTNet (2018)
- `bai2018tcn` — TCN (2018)
- `salinas2020deepar` — DeepAR (2020)
- `vaswani2017attention` — Transformer (2017)
- `zhou2021informer` — Informer (2021, AAAI Best Paper)
- `zhou2022fedformer` — FEDformer (2022, ICML)
- `liu2022film` — FiLM (2022, NeurIPS)
- `yi2024fredf` — Frequency-domain MLPs (2024)
- `xu2024fits` — FITS (2024)（已有）
- `das2024longterm` — Long-term Forecasting Survey

**状态空间模型：**
- `gu2022s4` — S4 (2022, ICLR)
- `gu2023mamba` — Mamba (2023)（已有）
- `ahamed2024timemachine` — TimeMachine (2024)
- `hu2024timessm` — Time-SSM (2024)
- `peng2024mou` — MoU (2024)

**异常检测：**
- `su2019omnianomaly` — OmniAnomaly (2019, KDD)
- `audibert2020usad` — USAD (2020, KDD)
- `xu2022anomaly` — Anomaly Transformer (2022, ICLR)（已有）
- `zhang2022tfad` — TFAD (2022)
- `wu2024catch` — CATCH (2024)
- `li2019madgan` — MAD-GAN (2019)
- `zhao2020mtadgat` — MTAD-GAT (2020)
- `yang2023dcdetector` — DCdetector (2023, KDD)

**跨变量建模：**
- `zhang2023crossformer` — Crossformer (2023)（已有）
- `liu2024itransformer` — iTransformer (2024)（已有）
- `cheng2025duet` — DUET (2025)（已有）
- `nie2023patchtst` — PatchTST (2023)（已有）

**综述：**
- `wen2023tssurvey` — Time Series Survey (2023)
- `wang2024deeptsmodels` — Deep Time Series Models Survey (2024)
- `darban2022adsurvey` — Anomaly Detection Survey (2022)

> [!IMPORTANT]
> 近两年（2024-2026）的论文占比应达到 40% 以上，五年内（2022-2026）的论文占比应达到 70% 以上。

---

### 写作风格要求

参照 chapter3.tex 和 paper1.txt 的写作风格：

1. **研究背景**：从宏观应用场景切入，配合具体数据或案例说明重要性
2. **研究现状**：按技术路线分类，每类按时间线梳理，重点介绍代表性工作的核心思想和局限性
3. **问题总结**：明确指出 2-4 个核心问题，与后续章节的贡献一一对应
4. **研究内容**：逐条列出贡献，每条用一段话概括方法和创新点
5. **结构安排**：逐章简述内容

---

### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

将当前的模板使用说明内容完全替换为正式的绪论内容。预计 350-450 行 LaTeX 代码。

### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

追加约 30-40 条新的 BibTeX 条目，涵盖时间序列预测、异常检测、状态空间模型等方向的经典和最新文献。

### [MODIFY] [AGENT.md](file:///Users/wuziao/PycharmProjects/SAMBA/AGENT.md)

更新第一章状态为"✅ 已完成"，并在变更日志中记录。

---

## Verification Plan

### Manual Verification

- 在 LaTeX 项目目录下执行完整编译流程：`xelatex → bibtex → makeindex → xelatex × 2`，确认无编译错误
- 检查所有 `\cite{}` 和 `\ref{}` 引用是否正确解析
- 检查近两年论文占比是否达到 40% 以上
- 检查全文行文风格是否与 chapter3.tex 保持一致
- 检查页数是否在 8-12 页范围内（符合硕士论文绪论的典型长度）


---
生成时间: 2026/4/14 18:09:14
planId: b15f0de9-1507-4076-a45a-14b779f07f51
plan_status: review