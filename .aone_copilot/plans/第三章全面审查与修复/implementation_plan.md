# 第三章 TSSM 全面审查与修复

## User Review Required

> [!CAUTION]
> **FreEformer、SKOLR、CFPT 三个基线方法的 BibTeX 条目在 reference.bib 中完全缺失**，编译时这三个引用显示为 "?"。需要用户确认这三篇论文的准确信息（标题、作者、发表年份/venue）以补充 bib 条目。

> [!IMPORTANT]
> **ETTh1 数据集上 TSSM 的排名描述有误**：正文称 TSSM "平均 MSE 为 0.393"，但表中 TimeMixer Avg=0.363、SKOLR Avg=0.386 均优于 TSSM。需要用户确认是否要如实修正排名描述。

> [!WARNING]
> **Gumbel-Softmax 代码实际未引入 Gumbel 噪声**：代码中 `GumbelSoftmaxSampler.forward()` 直接返回原始概率。论文描述为"Gumbel-Softmax 采样"可能被审稿人质疑。建议在论文中补充说明"为保证训练稳定性，实际采用软采样方式"。

## Proposed Changes

### 修复 BibTeX 缺失条目（🔴 严重）

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)
补充 FreEformer (`freeformer2025`)、SKOLR (`skolr2025`)、CFPT (`cfpt2025`) 三条 BibTeX 条目。需要通过 `tbstars-scholar-paper-search` skill 或 `web_search` 搜索这三篇论文的准确信息。

---

### 修复超参数敏感性分析符号（🔴 严重）

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)
- **第 517 行**：将 `$d_{model}$` → `$d_{\text{model}}$`，`$L_{patch}$` → `$L_{\text{patch}}$`，`$N_{layers}$` → `$N_{\text{layers}}$`，`$d_{state}$` → `$d_{\text{state}}$`
- 同行默认值声明也统一修正

---

### 修复 ETTh1 排名描述（🔴 严重）

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)
- **第 387-389 行**（主实验分析第 2 点）：修正 ETTh1 的排名描述，如实说明 TSSM 平均 MSE=0.393 排第 4，次于 TimeMixer（0.363）、SKOLR（0.386）
- 重写分析措辞：强调 TSSM 在 96 步上取得最优，但平均性能略逊于 TimeMixer，原因可能是 ETTh1 变量数少（7 个），SSE 分支的优势不明显

---

### 补充 Gumbel-Softmax 实现说明（🟡 中等）

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)
- **第 196-198 行**（Gumbel-Softmax 描述段落）：在现有描述后补充一句说明："为保证训练稳定性，本文实现中采用软采样方式，即直接使用相似度矩阵的 Softmax 概率作为掩码权重，未引入 Gumbel 噪声扰动。"

---

### 修复效率分析表 MSE 差异说明（🟡 中等）

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)
- **第 566 行**（效率分析表 caption 或正文）：补充说明"表中 MSE 为预测长度 96 的单步结果"

---

### 修复 N 符号含义不一致（🟡 中等）

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)
- **第 278-282 行**（MSE/MAE 公式）：将公式中的 $N$（测试样本数量）改为 $M$，避免与模型描述中 $N$（变量数量）混淆

---

### 修复超参数默认值表述（🟡 中等）

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)
- **第 517 行**：将"各超参数的默认值分别为"改为"在 Weather 和 Traffic 数据集上，各超参数的默认值分别为"

---

### 缩短频谱热力图题注（🟢 建议）

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)
- **第 507-508 行**：将长题注"ETTh1 数据集上的频谱相似度分析。上左：7 个通道..."缩短为"ETTh1 数据集上的频谱相似度分析"
- 将布局描述（上左/上右/下方）移到图之前的正文中

---

### 确认效率表中 TSSM 和 SDE-Mamba 的 MSE（🟡 中等）

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)
- **第 570 行**（效率分析表）：确认 TSSM MSE=0.368 对应 Traffic 预测长度 96 的值（主实验表第 357 行确认为 0.368，一致）
- 确认 SDE-Mamba MSE=0.400 来自 SDE 原论文（论文已注明"引用自 SDE 论文"），与主实验表 Traffic 96 步值 0.604 不一致——需检查主实验表中 SDE-Mamba 的 Traffic 96 步数据

## Verification Plan

### Automated Tests
```bash
cd /Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
```
- 检查编译输出中是否有 `LaTeX Warning: Citation ... undefined`
- 检查编译输出中是否有 `LaTeX Warning: Reference ... undefined`
- 确认输出页数与修改前一致（119 页左右）

### Manual Verification
- 用户确认 FreEformer/SKOLR/CFPT 三篇论文的准确 bib 信息
- 用户确认 ETTh1 排名描述修正措辞
- 用户确认 SDE-Mamba 效率表中 MSE=0.400 的数据来源

---
生成时间: 2026/4/23 16:50:45
planId: 
plan_status: review