
# 多变量时间序列异常检测领域调研报告

## Proposed Changes

### 调研报告文档

#### [NEW] [anomaly_detection_survey.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/anomaly_detection_survey.tex)

独立的 LaTeX 调研文档，不纳入论文正文，使用 `standalone` 或 `article` 文档类。覆盖以下 13 个要点，每个要点 1-2 段，总计约 3000-5000 字：

**第一部分：领域概述（要点 1-3）**
- **1. 研究背景**：工业监控、航天遥测、网络安全等场景中异常检测的重要性；多变量时间序列异常检测（MTS-AD）的核心挑战（高维、时序依赖、异常稀疏）
- **2. 研究现状**：四大范式的发展脉络（基于重构→基于预测→基于对比学习→基于频域），2024-2025 年的最新趋势（SSM/Mamba 引入、频域分片、双域融合）
- **3. 问题定义**：形式化定义 MTS-AD 问题，包括输入 $\mathbf{X} \in \mathbb{R}^{T \times N}$、输出异常标签 $\mathbf{y} \in \{0,1\}^T$、训练集仅含正常数据的无监督设定

**第二部分：方法论（要点 4-6）**
- **4. 范式**：详述四大范式（重构、预测、对比学习、混合），每种范式的代表方法和优缺点
- **5. 数据集**：PSM、MSL、SMAP、SMD、SWaT 五大基准数据集的来源、规模、变量数、异常比例
- **6. 指标**：Precision、Recall、F1-Score、Point-Adjust (PA) 协议的定义和争议

**第三部分：SOTA 与基线（要点 7-8）**
- **7. SOTA 指标值**：汇总 2024-2025 年最新方法在五大数据集上的 F1 分数对比表
- **8. 基线模型**：10 个代表性基线的简介、所属顶会、核心思想（Anomaly Transformer/ICLR'22、TimesNet/ICLR'23、DCdetector/KDD'23、PatchTST/ICLR'23、CATCH/2024、MAAT/2025、FKM-AD/2024 等）

**第四部分：我们的模型 FSSM-AD（要点 9-13）**
- **9. 解决的问题**：三个核心问题（频域粒度过粗、通道融合极化、单一评分局限）
- **10. 来源**：技术来源追溯（CATCH 的频域分片思想 + FKM-AD 的 Fourier-KAN-Mamba 架构 + 自研的能量感知通道融合和双域评分）
- **11. 优势**：相比基线的三大优势（频带级建模、自适应通道融合、双域互补评分）
- **12. 结构**：FSSM-AD 完整架构描述（RevIN → FFT+频域分片 → Fourier-KAN → CFM → Mamba → GST → 重构头 → 双域评分）
- **13. 数据流图**：使用 drawio-skill 绘制 FSSM-AD 数据流图（.drawio 格式），展示从输入到输出的完整数据流和维度变化

---

### 数据流图

#### [NEW] [fssm_ad_dataflow.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/fssm_ad_dataflow.drawio)

使用 drawio-skill 绘制 FSSM-AD 数据流图，展示：
- 输入 `[B, T, N]` 到输出 `[B, T, N]` 的完整数据流
- 每个模块的输入/输出维度标注
- 关键模块之间的连接关系
- 双域异常评分的分支结构

---

### 参考文献

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

补充调研报告中引用的新参考文献 BibTeX 条目（仅补充 reference.bib 中尚不存在的条目）。预计新增约 5-10 条，包括：
- CATCH (Wu et al., 2024) — 如不存在
- Fourier-KAN-Mamba / FKM-AD (Wang et al., 2024) — 如不存在
- MAAT (Sellam et al., 2025) — 如不存在
- Learn Hybrid Prototypes (ICLR 2025)
- TAB Benchmark (VLDB 2025)
- Deep Learning for TSAD Survey (ACM Computing Surveys 2024)

---

### AGENT.md 更新

#### [MODIFY] [AGENT.md](file:///Users/wuziao/PycharmProjects/SAMBA/AGENT.md)

在变更日志顶部插入一条记录，记录调研报告的完成情况。

---

## 已收集的关键素材

### 论文搜索结果（星辰学术）

| 论文 | 作者 | 年份 | 核心思想 |
|------|------|------|----------|
| CATCH | Wu et al. | 2024 | 频域分片 + 通道融合 + 双层多目标优化 |
| Fourier-KAN-Mamba (FKM-AD) | Wang et al. | 2024 | Fourier层 + KAN + Mamba + 时间门控 |
| MAAT | Sellam et al. | 2025 | Mamba + Adaptive Anomaly Transformer + 关联差异 |
| DCdetector | Yang et al. | 2023 | 双注意力对比学习 (KDD'23) |
| Anomaly Transformer | Xu et al. | 2022 | 关联差异 + 先验关联 (ICLR'22) |
| TimesNet | Wu et al. | 2023 | 时频2D变换 (ICLR'23) |
| Learn Hybrid Prototypes | — | 2025 | 混合原型学习 (ICLR'25) |
| Adaptive State-Space Mamba | Zhang & Li | 2025 | 自适应SSM实时异常检测 |

### FSSM-AD 实验数据（来自 chapter4.tex）

| 数据集 | FSSM-AD F1 | 次优 F1 (FKM-AD) | 提升 |
|--------|-----------|------------------|------|
| PSM | 99.28% | 99.00% | +0.28 |
| MSL | 91.27% | 90.66% | +0.61 |
| SMAP | 96.66% | 96.26% | +0.40 |
| SMD | 88.71% | 87.98% | +0.73 |
| SWaT | 89.50% | 88.89% | +0.61 |

---

## Verification Plan

### Manual Verification
- 用户检查调研报告内容的准确性和完整性
- 用户确认 LaTeX 文档可独立编译
- 用户确认数据流图的正确性


---
生成时间: 2026/4/17 16:00:59
planId: 
plan_status: review