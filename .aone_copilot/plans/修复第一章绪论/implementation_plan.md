
# 修复第一章绪论：叙事逻辑重构与文献扩充

## User Review Required

> [!IMPORTANT]
> **核心叙事逻辑调整**：当前第一章将"预测"和"异常检测"作为两个独立方向并列综述，但实际论文的逻辑是：第四章的异常检测是在第三章预测技术基础上的**延伸应用**，采用"预测驱动"的范式。第一章需要重构为"预测为主线，异常检测为预测能力的拓展应用"的递进叙事。

> [!IMPORTANT]
> **关于图表**：调研结果显示，3篇参考论文中仅1篇（paper1）在第一章有2张图，其余2篇均无图表。绪论中加图不是必须的，但可以考虑加一张"论文整体研究框架图"来展示两章工作的递进关系和技术传承。**请确认是否需要添加此图**——如果添加，需要后续生成图片文件；如果不添加，则保持纯文字。

## Proposed Changes

### 1. 研究背景与意义（1.1节）

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

**当前问题**：研究背景仅1段，过于简短，缺少具体应用场景和数据支撑。

**修改方案**：
- 扩充为2-3段，增加具体应用场景（金融、气象、工业监控、医疗等）
- 增加数据规模和实际需求的描述，说明时间序列分析的重要性
- **关键调整**：在背景中自然引出"预测"是核心任务，而"异常检测"是预测能力在安全监控领域的重要延伸应用，两者共享序列建模的技术基础
- 新增引用约 5-8 篇（时间序列分析综述、应用领域文献）

---

### 2. 国内外研究现状（1.2节）—— 核心重构

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

**当前问题**：1.2.1（预测）和 1.2.2（异常检测）完全独立，没有建立递进关系。

**修改方案**：重构 1.2 节的叙事结构，建立"预测 → 预测驱动异常检测"的递进逻辑。

#### 1.2.1 多变量时间序列预测方法（扩充引用）

当前已有5个技术类别的综述，内容较完整。主要工作：
- 每个类别补充 2-3 篇近两年（2024-2025）的代表性文献，使预测部分引用从约30篇增至约40篇
- 补充的文献方向：
  - RNN/CNN 类：SCINet\cite{liu2022scinet}、TimesNet\cite{wu2023timesnet}
  - Transformer 类：Crossformer\cite{zhang2023crossformer}（已有）、TimeXer\cite{wang2024timexer}
  - SSM 类：S-Mamba\cite{wang2024smamba}、MambaTS\cite{xu2024mambats}
  - 频域类：FiLM\cite{zhou2022film}、SparseTSF\cite{lin2024sparsetsf}
  - 跨变量类：CARD\cite{wang2024card}、ModernTCN\cite{liu2024moderntcn}（已有）
  - 线性模型：TiDE\cite{das2023tide}
- 在预测综述末尾增加一段**过渡文字**，说明预测技术的成熟为其在下游任务（如异常检测）中的应用奠定了基础

#### 1.2.2 基于预测的时间序列异常检测方法（重构叙事）

**核心改动**：将原来的"异常检测方法综述"重构为"**预测技术在异常检测中的应用**"视角。

- 开头段落重写：从"预测能力的延伸"角度引入异常检测，说明异常检测的核心范式之一就是"预测驱动"——通过预测正常模式，将预测偏差作为异常信号
- 保留原有4个类别（重构、预测、关联差异、频域），但调整叙述重心：
  - 重构类方法：强调其本质是"预测/重构正常模式"
  - 预测类方法：作为核心类别重点展开，这正是本文第四章的技术路线
  - 关联差异类：简化篇幅
  - 频域类：强调频域特征对预测偏差的增强作用
- 补充引用约 5-8 篇异常检测文献

#### 1.2.3 现有研究的主要问题（调整逻辑）

- 将4个问题重新组织，建立递进关系：
  - 问题(1)(2)(3)：预测任务本身的挑战（时间/变量维度纠缠、非平稳性、跨变量粗粒度）→ 对应第三章 TSSM
  - 问题(4)：当预测技术应用于异常检测时的新挑战（频域信息利用不足）→ 对应第四章 FSSM-AD
- 增加一段过渡文字，明确说明"解决预测任务的核心挑战后，进一步探索预测技术在异常检测中的应用潜力"

---

### 3. 本文研究内容（1.3节）—— 强化递进关系

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

- 在 TSSM 和 FSSM-AD 的描述之间增加过渡句，明确 FSSM-AD 是在 TSSM 技术基础上的延伸
- FSSM-AD 的描述中强调"预测驱动"的定位，与 chapter4.tex 的叙事保持一致
- 措辞调整：将"异常检测"包装为"预测驱动的异常检测"，强调其预测本质

---

### 4. 论文结构安排（1.4节）—— 微调措辞

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)

- 第四章描述中强调"在第三章预测技术基础上"的递进关系
- 确保与 1.3 节的叙事一致

---

### 5. 参考文献库扩充

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

- 新增约 20-25 条 BibTeX 条目，覆盖：
  - 时间序列分析应用领域综述（3-5篇）
  - 预测方法补充文献（8-10篇）
  - 异常检测补充文献（5-8篇）
  - 其他基础方法文献（2-3篇）
- 优先选择近两年（2024-2025）的高引论文

---

### 6. 关于图表的决策

**调研结论**：3篇参考论文中仅1篇在第一章有图，不是必须项。

**建议方案**：
- 方案A（推荐）：不加图表，保持当前纯文字风格，与 paper2、paper3 一致
- 方案B：添加一张"论文整体研究框架图"，展示 TSSM → FSSM-AD 的技术递进关系

---

### 7. AGENT.md 更新

#### [MODIFY] [AGENT.md](file:///Users/wuziao/PycharmProjects/SAMBA/AGENT.md)

- 更新第一章状态描述
- 在变更日志中记录本次修改

## Verification Plan

### Automated Tests
- 在 LaTeX 项目目录下执行完整编译：`cd SEUThesisLatexTemplate-master && xelatex main && bibtex main && xelatex main && xelatex main`
- 检查编译无错误，确认所有新增 `\cite{}` 引用的 key 在 reference.bib 中存在
- 检查无 undefined reference 警告（除已知的 chp:related_work 和 chp:conclusion）

### Manual Verification
- 用户审阅第一章内容，确认：
  1. 预测与异常检测的递进叙事逻辑是否合理
  2. "预测驱动"的包装是否与开题方向一致
  3. 引用数量和质量是否满足要求
  4. 整体行文风格是否与第三、四章一致


---
生成时间: 2026/4/14 19:36:20
planId: a98ef2ab-d5f8-4de2-b42c-c4a2590375bb
plan_status: review