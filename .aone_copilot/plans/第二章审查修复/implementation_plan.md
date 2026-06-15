### 第二章审查修复 ###
修复第二章"相关工作与理论基础"中发现的引用格式不一致、Gumbel-Softmax 描述与实现差异、符号不一致问题，并补充 2-3 张核心示意图（占位符+可视化图）。


# 第二章审查修复

修复第二章中发现的引用格式、理论描述准确性、符号一致性问题，并补充示意图。

## Proposed Changes

### 引用格式修复

#### [MODIFY] [chapter2.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter2.tex)

**修复1：~22 处 `\cite` → `\citen`**

判断规则同第一章：方法名/作者名作为句子主语或成分时用 `\citen`，句末纯标注保留 `\cite`。

需要修改的引用（按段落分组）：

**§2.1 状态空间模型段：**
- `S4\cite{gu2022s4}通过` → `S4\citen{gu2022s4}通过`（L66）
- `Gu 等人\cite{gupta2022diagonal}发现` → `Gu 等人\citen{gupta2022diagonal}发现`（L80）
- `S4D\cite{gupta2022diagonal}` → `S4D\citen{gupta2022diagonal}`（L82，方法名并列作主语）
- `S5\cite{smith2023s5}` → `S5\citen{smith2023s5}`（L82）
- `Liquid-S4\cite{hasani2023liquid}` → `Liquid-S4\citen{hasani2023liquid}`（L82）
- `Gu 和 Dao\cite{gu2023mamba} 提出了` → `Gu 和 Dao\citen{gu2023mamba} 提出了`（L87）
- `Dao 和 Gu\cite{dao2024mamba2} 进一步提出了` → `Dao 和 Gu\citen{dao2024mamba2} 进一步提出了`（L108）
- L110 大段方法名并列（S-Mamba、SiMBA、Timer、Chronos、MOMENT、UniTS、TTMs、ModernTCN、CrossGNN、TimeSiam、TFB、TimeSeriesLib 等）：全部 `\cite` → `\citen`

**§2.2 序列分解段：**
- `Autoformer\cite{wu2021autoformer} 首次将` → `Autoformer\citen{wu2021autoformer} 首次将`（L126）
- `ETSformer\cite{woo2022etsformer} 借鉴` → `ETSformer\citen{woo2022etsformer} 借鉴`（L140）
- `TimeMixer\cite{wang2024timemixer} 提出` → `TimeMixer\citen{wang2024timemixer} 提出`（L140）
- `Non-stationary Transformer\cite{liu2022nonstationary} 通过` → `Non-stationary Transformer\citen{liu2022nonstationary} 通过`（L140）

**§2.3 频域分析段：**
- `FEDformer\cite{zhou2022fedformer} 提出` → `FEDformer\citen{zhou2022fedformer} 提出`（L182）
- `FreTS\cite{yi2024frequency} 证明了` → `FreTS\citen{yi2024frequency} 证明了`（L184）
- `FITS\cite{xu2024fits} 进一步` → `FITS\citen{xu2024fits} 进一步`（L184）
- `FreDo\cite{liu2024frednormer} 则从` → `FreDo\citen{liu2024frednormer} 则从`（L184）
- `CATCH\cite{wu2024catch} 将频谱` → `CATCH\citen{wu2024catch} 将频谱`（L186）
- `FreDN\cite{an2025fredn} 提出了` → `FreDN\citen{an2025fredn} 提出了`（L188）
- `DUET\cite{chen2024duet,cheng2025duet} 提出` → `DUET\citen{chen2024duet,cheng2025duet} 提出`（L188）

**§2.4 其他关键技术段：**
- `KAN\cite{liu2024kan}是` → `KAN\citen{liu2024kan}是`（L200 附近）
- `Fourier-KAN\cite{xu2024fourierkan} 提出` → `Fourier-KAN\citen{xu2024fourierkan} 提出`（L218）

> [!WARNING]
> 以下引用应**保留** `\cite`（上标引用），因为它们是句末纯标注或定义术语的括号内引用：
> - `\cite{kalman1960new}` — 句末标注
> - `\cite{gu2022s4}` — §2.1 首段句末标注（L9，与 L66 主语位置的不同）
> - `\cite{gu2023mamba}` — §2.1 首段句末标注（L9）
> - `\cite{gu2020hippo}` — 句末标注
> - `\cite{cleveland1990stl}` — 句末标注
> - `\cite{huang1998emd}` — 句末标注
> - `\cite{oppenheim1999discrete}` — 句末标注
> - `\cite{yi2023survey}` — 句末标注
> - `\cite{cooley1965fft}` — 句末标注
> - `\cite{kolmogorov1957representation}` — 句末标注
> - `\cite{jang2017categorical,maddison2017concrete}` — Gumbel-Softmax 定义处句末标注
> - `\cite{kim2022reversible}` — RevIN 定义处句末标注
> - `\cite{ulyanov2016instance}` — 句末标注
> - `\cite{nie2023patchtst}` — 句末标注
> - `\cite{liu2024itransformer}` — 句末标注
> - `\cite{schmidl2022anomaly}` — 句末标注
> - `\cite{wu2021current}` — 句末标注

---

### Gumbel-Softmax 描述微调

#### [MODIFY] [chapter2.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter2.tex)

**修复2：§2.4.2 末尾补充实际实现说明**

第三章 L196 已明确说明"本文实现中采用软采样方式，即直接使用相似度矩阵的 Softmax 概率作为掩码权重，未引入 Gumbel 噪声扰动"。为保持二三章一致，在第二章 §2.4.2 末尾（L238）将原文：

```
本文第~\ref{chp:tssm}~章中的频谱相似度编码器（SSE）利用 Gumbel-Softmax 采样实现可微分的稀疏变量选择，使每个变量能够在训练过程中自适应地学习选择与其频谱特征最相似的少数变量进行信息聚合。
```

修改为：

```
本文第~\ref{chp:tssm}~章中的频谱相似度编码器（SSE）借鉴 Gumbel-Softmax 的思想实现可微分的稀疏变量选择。为保证训练稳定性，实际实现中采用 Softmax 软采样方式，直接使用相似度矩阵的概率作为掩码权重，使每个变量能够自适应地选择与其频谱特征最相似的少数变量进行信息聚合。
```

> [!NOTE]
> 这样第二章的描述与第三章 L196 的描述完全对齐，且不需要修改第三章。

---

### 符号统一

#### [MODIFY] [chapter2.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter2.tex)

**修复3：评价指标公式中 $S$ → $F$**

§2.5.1 的 MSE 和 MAE 公式中，预测长度使用 $S$，但第三章使用 $F$ 表示预测长度。修改 eq:ch2_mse 和 eq:ch2_mae 及其解释文字中的 $S$ → $F$。

---

### 补充示意图

#### [MODIFY] [chapter2.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter2.tex)

**修复4：补充 2-3 张示意图**

| 图编号 | 位置 | 内容 | 处理方式 |
|--------|------|------|----------|
| 图 2-1 | §2.1.1 经典 SSM 末尾 | SSM 信号流图（输入→状态→输出的递推关系 + 离散化后递推 vs 卷积双模式） | **占位符**（用户自行绘制） |
| 图 2-2 | §2.1.3 Mamba 末尾 | Mamba 选择性机制示意图（对比 S4 固定参数 vs Mamba 输入依赖参数） | **占位符**（用户自行绘制） |
| 图 2-3 | §2.2 序列分解末尾 | 序列分解可视化（原始序列 → 趋势 + 季节性分离效果） | **Python 生成**（使用 ETTh1 数据集示例，通过 MovingAvg 分解生成可视化 PDF） |

占位符格式：
```latex
\begin{figure}[htbp]
\centering
\fbox{\parbox{0.8\textwidth}{\centering\vspace{3cm}待补充：XXX示意图\vspace{3cm}}}
\caption{XXX}
\label{fig:xxx}
\end{figure}
```

---

### 编译验证

完成所有修改后，执行 `xelatex` 编译验证。

## Verification Plan

### Automated Tests
- 执行 `xelatex -interaction=nonstopmode main.tex` 编译验证
- 使用 `file_grep` 搜索 chapter2.tex 中残留的方法名+`\cite{` 模式，确认无遗漏
- 使用 `file_grep` 搜索 chapter2.tex 中的 `$S$` 确认已替换为 `$F$`

### Manual Verification
- 用户检查编译后的 PDF，确认引用显示格式正确
- 用户替换占位图为正式图片


updateAtTime: 2026/4/23 19:28:14

planId: ec7208ff-81c3-4fcb-903e-5edcabc02361