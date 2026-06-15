
# 第四章 FSSM-AD 全面审查与修复

## User Review Required

> [!CAUTION]
> **双域评分公式与代码实现严重不一致**：论文中使用凸组合形式 $S = \lambda \cdot S_{\text{temp}} + (1-\lambda) \cdot S_{\text{energy}}$（λ=0.5），但代码中使用加法形式 $S = S_{\text{temp}} + \lambda \cdot S_{\text{energy}}$（λ=0.2）。这是**最严重**的问题，可能导致专家质疑实验数据的真实性。请确认：实验数据是用哪个公式、哪个 λ 值跑出来的？

> [!IMPORTANT]
> 以下修改将统一论文描述与代码实现，但需用户确认实验数据对应的实际公式和参数。

## Proposed Changes

### 组件一：公式与代码一致性修复（最高优先级）

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

**问题 1 🔴：双域评分公式形式不一致**
- **现状**：论文式 (4.16) 使用凸组合形式 `S(t) = λ·S_temp + (1-λ)·S_energy`，λ 默认 0.5
- **代码实际**：加法形式 `S = S_temp + λ·S_energy`，λ 默认 0.2
- **修复方案**：将论文公式改为与代码一致的加法形式，λ 改为 0.2
- **涉及位置**：
  - 式 (4.16) 公式本身
  - 式 (4.16) 下方的 λ 默认值描述（0.5→0.2）
  - 式 (4.16) 下方的退化分析文字（删除"λ=1 退化为纯时域"等描述）

**问题 2 🔴：超参数敏感性分析中 λ 的默认值和分析文字**
- **现状**：超参数敏感性分析中写 `λ=0.5` 为默认值，且分析写"S = λ·S_temp + (1-λ)·S_energy"
- **修复方案**：将默认值改为 0.2，公式改为加法形式，重写分析文字
- **涉及位置**：4.3.3 节超参数敏感性分析中关于 λ 的段落

**问题 3 🟡：超参数设置表中 λ 的值**
- **现状**：表 4-4 中 `双域融合系数 λ = 0.5`
- **修复方案**：改为 `0.2`

---

### 组件二：题注过长问题修复

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

**问题 4 🟢：图 4-3（频域分片对比图）题注后的长段描述性文字**
- **现状**：图 4-3 的 caption 是简洁的"时域分片与频域分片的对比"，但紧接其后有一大段描述性文字（以"为直观理解..."开头），该段落应在图之前出现
- **修复方案**：将描述性段落移到 `\begin{figure}` 之前，使行文逻辑为"先描述→后放图"

**问题 5 🟢：异常检测可视化图和双域评分曲线图的题注检查**
- **现状**：图 4-5 题注"FSSM-AD 在 PSM 和 MSL 数据集上的异常检测结果可视化"（合理）
- **现状**：图 4-6 题注"FSSM-AD 在 PSM 数据集上的双域异常评分曲线"（合理）
- **但**：正文中在图之前有大段描述性文字（包含颜色说明等），这些应该保留在正文中，不要移到题注中（当前已正确）

---

### 组件三：逻辑一致性修复

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

**问题 6 🟡：研究动机与解决方案的对应关系不够显式**
- **现状**：4.1 节提出 3 个问题/动机，4.2 节提出 5 个模块，但缺少显式的对应说明
- **修复方案**：在 4.2 节开头增加一句过渡，明确"针对 4.1 节分析的三个问题，本节分别设计了频域分片（解决问题 1）、能量感知通道融合（解决问题 2）、双域异常评分（解决问题 3）"

**问题 7 🟡：CFM 中 Z 的维度描述省略 L 维导致理解困难**
- **现状**：4.2.3 节描述 CFM 输入为 $\mathbf{Z} \in \mathbb{R}^{N \times D}$（省略批次和频带维度），但后面式 (4.12) 计算"第 l 个频带"的能量分数
- **修复方案**：在 CFM 开头明确说明"CFM 在每个频带内独立地对 N 个变量进行融合。以下公式中省略批次维 B 和频带维 L，仅展示单个频带内的计算"

---

### 组件四：排版与格式优化

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

**问题 8 🟢：消融实验分析段落的编号风格与第三章不一致**
- **现状**：第四章使用 `\textbf{频域分片的贡献。}\quad` 格式
- **第三章**：使用 `\textbf{（1）xxx}` 编号格式
- **修复方案**：保持第四章当前风格（加粗标题+段落），因为第四章的消融分析更详细，每个模块一段，比编号更清晰。两种风格均属于可接受的学术写作方式，无需强制统一。

**问题 9 🟢：本章小结中的数据引用需与正文一致**
- **现状**：小结中提到"20 个评测点中的 16 个上取得了最优性能"，"参数量仅为 CATCH 的 61%、显存占用仅为 TimesNet 的 49%"
- **检查**：这些数据需与正文表格一致（CATCH 4.67M, FSSM-AD 2.83M → 2.83/4.67=60.6%≈61% ✅；TimesNet 3812 MiB, FSSM-AD 1856 MiB → 1856/3812=48.7%≈49% ✅）
- **修复方案**：数据引用正确，无需修改

**问题 10 🟢：超参数敏感性分析的图引用**
- **现状**：引用 `fig:fssm_ad_hyperparam`，对应 `figures/content/fssm_ad_hyperparam.pdf`
- **检查**：需确认该图文件是否存在

---

### 组件五：占位图状态确认

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

**问题 11 🟡：确认占位图状态**
- 图 4-5 `anomaly_detection_vis.pdf` — 需确认是否存在
- 图 4-6 `dual_score_vis.pdf` — 需确认是否存在
- 图 4-4 `fssm_ad_hyperparam.pdf` — 需确认是否存在
- **修复方案**：如果图片文件不存在，将对应的 `\includegraphics` 替换为 `\fbox` 占位，并在注释中说明

---

## Verification Plan

### Automated Tests
- 编译验证：`cd SEUThesisLatexTemplate-master && xelatex main.tex && bibtex main && xelatex main.tex && xelatex main.tex`
- 检查编译日志中是否有 undefined reference 警告

### Manual Verification
- 逐一检查修改后的公式、λ 值、题注是否与代码一致
- 检查超参数敏感性分析的文字是否与新的公式形式自洽


---
生成时间: 2026/4/23 15:19:55
planId: 
plan_status: review