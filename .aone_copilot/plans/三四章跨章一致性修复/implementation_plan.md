### 三四章跨章一致性修复 ###
统一第三章和第四章的数学符号体系、引用格式，消除所有跨章不一致问题。以"三四章为基准"的原则，确保两章自洽后固定，后续其他章节以此为准。


# 第三、四章跨章一致性修复

## Proposed Changes

### 1. 符号统一方案

基于学术论文惯例调研和"三四章一致"原则，采用以下统一符号体系：

| 概念 | 统一符号 | 来源依据 | 需改动章节 |
|------|---------|---------|-----------|
| 回看窗口长度 | $L$ | 两章已一致 | 无需改动 |
| 频带 Patch 数量 | $L_p$ | 消除第四章 $L$ 二义性 | 改第四章 |
| 序列长度（FFT前） | $T$（第四章保留） | 与 CATCH 惯例一致 | 无需改动 |
| 模型维度 | $D$ | Mamba 原文惯例，两章统一 | 改第三章 |
| SSM 状态维度 | $D_s$ | 两章统一 | 改第三章（超参数表+超参分析） |
| 预测长度 | $F$ | 两章已一致 | 无需改动 |
| 频域维度（第三章 SSE） | $F_s$ | 消除第三章 $F$ 二义性 | 改第三章 |

> [!IMPORTANT]
> 两章的分片长度/步长符号不同：第三章用 `Patch 长度`（无数学符号）/ `$L_{\text{patch}}$`，第四章用 `$P$` / `$S_p$`。由于两章的分片操作发生在不同域（时域 vs 频域），使用不同符号是合理的，不做统一。但第三章超参数表中应补充数学符号以保持风格一致。

---

### 2. 第三章修改

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

**2.1 模型维度符号统一：`$d_{\text{model}}$` → `$D$`**

涉及位置：
- L280 超参数表：`模型维度 $d_{\text{model}}$` → `模型维度 $D$`
- L516 超参分析引言：`模型维度 $d_{\text{model}}$` → `模型维度 $D$`
- L527 超参分析段落：`$d_{\text{model}}$` → `$D$`（多处）

**2.2 SSM 状态维度符号统一：`$d_{\text{state}}$` → `$D_s$`**

涉及位置：
- L283 超参数表：`$d_{\text{state}}$` → `$D_s$`
- L533 超参分析段落：`$d_{\text{state}}$` → `$D_s$`（多处）

**2.3 频域维度符号去二义性：`$F$` → `$F_s$`（仅 SSE 部分）**

涉及位置（第三章 SSE 节中表示频域维度的 $F$）：
- L173：`$\mathbb{R}^{F}$` → `$\mathbb{R}^{F_s}$`，`$F = \lfloor L/2 \rfloor + 1$` → `$F_s = \lfloor L/2 \rfloor + 1$`
- L176：`$F$ 为频域维度` → `$F_s$ 为频域维度`
- L178：`$\mathbb{R}^{F}$` → `$\mathbb{R}^{F_s}$`
- L185：`$\mathbb{R}^{F \times F}$` → `$\mathbb{R}^{F_s \times F_s}$`

**2.4 基线方法表 `\cite` → `\citen`**

涉及位置：L308-L316，共 9 处。

---

### 3. 第四章修改

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

**3.1 频带 Patch 数量符号去二义性：`$L$` → `$L_p$`**

涉及位置（第四章中 $L$ 表示频带 Patch 数量的所有出现）：
- L51：`频谱以滑动窗口方式划分为 $L$ 个频带` → `$L_p$ 个频带`
- L56：`$L$ 个频带构成序列维度` → `$L_p$ 个频带`
- L75：`$L = \lfloor(2T - P) / S_p\rfloor + 1$` → `$L_p = \lfloor(2T - P) / S_p\rfloor + 1$`
- L79：`$l = 0, 1, \ldots, L-1$` → `$l = 0, 1, \ldots, L_p-1$`
- L93：`$N$ 个变量和 $L$ 个频带…$\mathbb{R}^{B \times L \times N \times D}$` → `$L_p$ 个频带…$\mathbb{R}^{B \times L_p \times N \times D}$`
- L111：`省略…频带维 $L$` → `频带维 $L_p$`
- L164：`$\mathbb{R}^{L \times D}$` → `$\mathbb{R}^{L_p \times D}$`
- L203：`频带维度 $L$ 与预测长度 $F$` → `频带维度 $L_p$ 与预测长度 $F$`

**3.2 基线方法表 `\cite` → `\citen`**

涉及位置：L296-L305，共 10 处。

**3.3 L256 `TSB-AD\cite` → `TSB-AD\citen`**

涉及位置：L256，1 处。

---

### 4. 编译验证

修改完成后进行完整编译验证：

```bash
cd SEUThesisLatexTemplate-master
xelatex main.tex
bibtex main
xelatex main.tex
xelatex main.tex
```

检查编译输出中是否有 `LaTeX Error` 或 `Undefined control sequence`。

## Verification Plan

### Automated Tests
- 编译验证：完整 xelatex + bibtex 编译流程，确认无错误
- 用 `file_grep` 搜索第三章中残留的 `d_{\text{model}}` 和 `d_{\text{state}}`，确认清理干净
- 用 `file_grep` 搜索第四章中残留的表示频带数量的独立 `$L$`，确认已全部替换为 `$L_p$`
- 用 `file_grep` 搜索两章中残留的 `\cite{` 在基线方法表中的使用

### Manual Verification
- 阅读编译后的 PDF，确认符号显示正确、公式排版无异常


updateAtTime: 2026/4/23 17:45:38

planId: ec7208ff-81c3-4fcb-903e-5edcabc02361