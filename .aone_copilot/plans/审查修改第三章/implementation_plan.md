### 审查修改第三章 ###
根据全面审查结果，修复第三章中发现的7个问题：消融分析语气、实验开头遗漏、TODO残留、题注过长、热力图位置调整等。

# 第三章全面审查修改计划

## Proposed Changes

### 数据合理性验证结果（无需修改）

> [!NOTE]
> 以下验证均已通过，无需修改：
> - 消融实验 TSSM(Full) 数据与主实验 Avg 完全一致（Weather/ETTh2/ETTm2/Traffic）
> - 主实验分析文字中所有数据引用正确（SDE-Mamba 0.288、FreEformer 0.165、SKOLR 0.398 等）
> - 补充实验（超参数/效率/Lookback）的所有百分比计算正确
> - 效率分析表 MSE 与主实验 Traffic 96 行一致
> - Lookback 分析中 TSSM 在所有长度下确实最优

---

### 组件1：消融实验分析文字语气修复

> [!IMPORTANT]
> 消融实验数据已填入表格，但分析文字中仍有7处使用"预期"推测性语气，在学术论文中极不合适，必须改为基于实际数据的陈述性表述。

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

**修改位置**：第488-498行，消融实验分析段落

需修改的7处"预期"：

1. "预期两个单分支变体的性能均会低于完整模型" → "两个单分支变体的性能均低于完整模型"
2. "w/o SSE 的性能下降幅度预期较小" → "w/o SSE 的性能下降幅度相对较小"
3. "w/o SSE 的性能下降预期更为显著" → "w/o SSE 的性能下降更为显著"
4. "w/o TDE 在所有数据集上均预期出现明显的性能下降" → "w/o TDE 在所有数据集上均出现了明显的性能下降"
5. "预期 w/o Gate 在所有数据集上均会出现性能下降" → "w/o Gate 在所有数据集上均出现了性能下降"
6. "预期移除序列分解后，模型在...上的性能下降更为显著" → "移除序列分解后，模型在...上的性能下降更为显著"
7. "预期 w/o Spectral 在高维多变量数据集...上的性能下降最为明显" → "w/o Spectral 在高维多变量数据集...上的性能下降最为明显"

---

### 组件2：实验与分析 section 开头段落更新

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

**修改位置**：第226行附近，`\section{实验与分析}` 开头段落

**当前内容**：只提及"对比实验、消融实验、可视化分析"三项

**修改为**：补充"超参数敏感性分析、效率分析、不同回看窗口长度分析"三个新增实验的描述

---

### 组件3：删除过时 TODO 注释

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

删除以下3行过时的 TODO 注释（对应功能均已完成）：

- **第95行**：`% TODO: 替换为实际图片后删除 fbox 占位框，取消 includegraphics 注释`
- **第161行**：同上
- **第486行**：`% TODO: 待消融实验完成后，将上表中的 "-" 替换为实际数值，并将最优结果加粗。`

---

### 组件4：精简频谱热力图题注

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

**修改位置**：第503行，频谱热力图 `\caption{}`

**当前**（~85字符）：
```
ETTh1 数据集上 SSE 模块学习到的变量间频谱相似度矩阵。颜色越深表示两个变量的频谱特征越相似，对角线表示变量自身的频谱特征，与其它变量的深色块则反映了频谱模式相近的变量对。
```

**修改为**（~25字符）：
```
ETTh1 数据集上 SSE 模块学习到的变量间频谱相似度矩阵
```

题注中的描述性文字移到正文中（第498-499行的分析段落中补充热力图的解读说明）。

---

### 组件5：频谱热力图位置调整

> [!NOTE]
> 频谱热力图展示的是 SSE 模块工作机制的可视化，属于模型可解释性而非消融实验。建议将其从消融实验小节移出，与前面的预测可视化组成统一的"可视化分析"板块，或独立为"模型可解释性分析"小节。
>
> 推荐方案：保留在消融实验小节末尾，但在引入文字中强化与消融实验（特别是 w/o Spectral 变体）的关联性，说明热力图是对 w/o Spectral 消融结果的补充解释。这样改动最小且逻辑自洽。

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

**修改位置**：第498-499行，热力图引入段落

强化引入文字，明确与 w/o Spectral 消融变体的关联。

---

### 组件6：更新本章小结

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

**修改位置**：本章小结段落

检查是否已包含三个新增实验的总结。如已包含则无需修改。

## Verification Plan

### Automated Tests
- 编译 LaTeX 确认无错误：`cd SEUThesisLatexTemplate-master && latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex`
- 搜索确认无"预期"残留：`grep -n '预期' chapters/chapter3.tex`
- 搜索确认无 TODO 残留：`grep -n 'TODO' chapters/chapter3.tex`

### Manual Verification
- 用户审阅修改后的消融实验分析文字，确认语气自然且符合学术规范
- 用户审阅实验开头段落更新是否完整准确

updateAtTime: 2026/4/22 14:35:57

planId: 