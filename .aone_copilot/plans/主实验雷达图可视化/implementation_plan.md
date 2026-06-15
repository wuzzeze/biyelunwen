### 主实验雷达图可视化 ###
为第三章和第四章各生成一张主实验结果雷达图（Radar Chart），每张图展示本章模型与5个代表性基线在各数据集上的性能对比，插入到主实验分析段落中。

# 主实验雷达图可视化

## Proposed Changes

### 雷达图生成脚本

#### [NEW] gen_tssm_radar.py(file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_tssm_radar.py)

生成第三章 TSSM 主实验雷达图，7 个轴对应 7 个数据集的 Avg MSE。

**数据源**（从 sub agent 调研结果提取）：

| 方法 | Weather | ETTh1 | ETTh2 | ETTm1 | ETTm2 | ECL | Traffic |
|------|---------|-------|-------|-------|-------|-----|---------|
| TSSM | 0.227 | 0.393 | 0.360 | 0.366 | 0.266 | 0.162 | 0.395 |
| iTransformer | 0.258 | 0.420 | 0.383 | 0.407 | 0.288 | 0.178 | 0.428 |
| SDE-Mamba | 0.288 | 0.526 | 0.526 | 0.481 | 0.306 | 0.213 | 0.609 |
| DLinear | 0.265 | 0.432 | 0.431 | 0.403 | 0.350 | 0.212 | 0.625 |
| TimesNet | 0.259 | 0.409 | 0.414 | 0.400 | 0.291 | 0.193 | 0.620 |
| SKOLR | 0.231 | 0.386 | 0.369 | 0.340 | 0.268 | 0.172 | 0.398 |

**指标反转方案**：使用 `score = 1 - MSE` 做变换（所有 Avg MSE 都在 0~1 范围内），使外圈=性能好。这样：
- TSSM Weather: `1 - 0.227 = 0.773`
- 最差的 SDE-Mamba Traffic: `1 - 0.609 = 0.391`

这种变换简单直观，论文图注中注明"值越大表示性能越好（1 - Avg MSE）"即可。

**展示方法**（6 条线）：
- TSSM（红色加粗填充，突出本章模型）
- iTransformer（Transformer 代表）
- SDE-Mamba（SSM 代表）
- DLinear（线性代表）
- TimesNet（CNN 代表）
- SKOLR（Koopman 代表）

**风格**：参考用户提供的第二张示例图（TimePro 风格），TSSM 用粗线+半透明填充突出显示。

---

#### [NEW] gen_fssm_ad_radar.py(file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_fssm_ad_radar.py)

生成第四章 FSSM-AD 主实验雷达图，5 个轴对应 5 个数据集的 Aff-F1。

**数据源**：

| 方法 | PSM | MSL | SMAP | SMD | SWaT |
|------|-----|-----|------|-----|------|
| FSSM-AD | 0.871 | 0.748 | 0.675 | 0.819 | 0.803 |
| iTransformer | 0.854 | 0.710 | 0.608 | 0.778 | 0.718 |
| DCdetector | 0.682 | 0.694 | 0.636 | 0.639 | 0.696 |
| DLinear | 0.831 | 0.725 | 0.586 | 0.769 | 0.736 |
| TimesNet | 0.842 | 0.734 | 0.625 | 0.789 | 0.793 |
| CATCH | 0.859 | 0.740 | 0.668 | 0.810 | 0.755 |

**指标方向**：Aff-F1 越大越好，直接画即可，外圈=性能好。

**展示方法**（6 条线）：
- FSSM-AD（红色加粗填充，突出本章模型）
- iTransformer（Transformer 代表）
- DCdetector（对比学习代表）
- DLinear（线性代表）
- TimesNet（时频变换代表）
- CATCH（频域分片代表，最强对手）

---

### LaTeX 插入

#### [MODIFY] chapter3.tex(file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

在主实验分析段落的合适位置（主实验表之后、结果分析文字之前或中间），插入 figure 环境引用 `tssm_radar.pdf`。

#### [MODIFY] chapter4.tex(file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

在主实验分析段落的合适位置（主实验表之后、结果分析文字之前），插入 figure 环境引用 `fssm_ad_radar.pdf`。

---

## Verification Plan

### Automated Tests
- 运行 `python3 gen_tssm_radar.py` 和 `python3 gen_fssm_ad_radar.py`，确认生成 PDF/SVG 无报错
- 运行 `latexmk -xelatex main.tex`，确认编译无报错

### Manual Verification
- 用户检查 PDF 中两张雷达图的视觉效果和数据准确性


updateAtTime: 2026/4/22 20:48:40

planId: 