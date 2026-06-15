### 图字体字号统一与中文化 ###
统一所有 AI 生成的 matplotlib 图的字体（中文宋体 + 英文 Times New Roman + STIX 数学字体），使用分档字号配置应对不同缩放比。清理用户手动画图的历史遗留脚本。中文化待后续用户看完 PDF 效果后另行决定。


# 统一图字体字号与清理历史遗留脚本

## 背景

当前 10 个 matplotlib 脚本 + 1 个预测可视化脚本的字体配置混乱（有的用 Times New Roman、有的用 STSong、有的用 Arial Unicode MS），字号也各不相同。需要统一字体配置。

同时，以下 5 张图是用户手动绘制的，**不做任何修改**：
- 图 2-1 `mamba_architecture.pdf`（Mamba 架构及其设计灵感来源）
- 图 3-1 `tssm_framework.pdf`（TSSM 模型整体架构）
- 图 3-2 `tde_architecture.pdf`（时间分解编码器结构）
- 图 3-3 `sse_architecture.pdf`（频谱相似度编码器结构）
- 图 4-1 `fssm_ad_architecture.pdf`（FSSM-AD 模型整体架构）

其中图 2-1 和图 4-1 存在历史遗留的生成脚本，需要清理。

## User Review Required

> [!IMPORTANT]
> 本次只统一字体配置（宋体 + Times New Roman + STIX），字号保持各脚本现有值不变。中文化工作待用户看完最终 PDF 效果后另行决定。

> [!WARNING]
> 修改后会重新生成所有 PDF/SVG 图片。文件名不变，LaTeX 端无需调整。

---

## Proposed Changes

### 公共配置模块

已存在 `figure_style.py`，提供分档字号配置。本次各脚本只使用其中的字体配置部分，字号保持各脚本原有值。

#### [MODIFY] [figure_style.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/figure_style.py)

简化为仅提供字体统一函数（不强制字号），各脚本自行控制字号：

```python
def apply_thesis_font():
    """仅统一字体，不覆盖字号"""
    plt.rcParams.update({
        'font.family': 'serif',
        'font.serif': ['STSong', 'Songti SC', 'SimSun', 'Times New Roman'],
        'mathtext.fontset': 'stix',
        'axes.unicode_minus': False,
    })
```

---

### 清理历史遗留脚本

以下脚本对应的图已由用户手动绘制，脚本为历史遗留，需删除：

#### [DELETE] [gen_fssm_ad_architecture.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_fssm_ad_architecture.py)

图 4-1 FSSM-AD 架构图，用户已手动重画。

#### [DELETE] [gen_mamba_selective.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_mamba_selective.py)

图 2-1 Mamba 架构图的旧版生成脚本，用户已手动重画。

#### [DELETE] [generate_mamba_selective_fig.py](file:///Users/wuziao/PycharmProjects/SAMBA/generate_mamba_selective_fig.py)

项目根目录下的更早期版本，同样已废弃。

---

### 统一字体：第三章图（4 个脚本）

#### [MODIFY] [gen_spectral_similarity_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_spectral_similarity_vis.py)

当前字体：`'Times New Roman'`。替换为 `apply_thesis_font()`，统一宋体 + TNR。

#### [MODIFY] [gen_tssm_radar.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_tssm_radar.py)

当前字体：`['STSong', 'Songti SC', 'SimSun', 'Arial Unicode MS']`（sans-serif）。替换为 `apply_thesis_font()`，改为 serif 系列。

#### [MODIFY] [gen_hyperparameter_sensitivity.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_hyperparameter_sensitivity.py)

当前字体：`['Times New Roman']` serif。替换为 `apply_thesis_font()`。

#### [MODIFY] [gen_lookback_analysis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_lookback_analysis.py)

当前字体：`['Times New Roman']` serif。替换为 `apply_thesis_font()`。

---

### 统一字体：第四章图（4 个脚本）

#### [MODIFY] [gen_freq_patching_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_freq_patching_vis.py)

当前字体：`'Times New Roman'`（family 直接设为字体名）。替换为 `apply_thesis_font()`。

#### [MODIFY] [gen_anomaly_detection_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_anomaly_detection_vis.py)

当前字体：`['Times New Roman']` serif。替换为 `apply_thesis_font()`。

#### [MODIFY] [gen_dual_score_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_dual_score_vis.py)

当前字体：`['Times New Roman']` serif。替换为 `apply_thesis_font()`。

#### [MODIFY] [gen_fssm_ad_hyperparam.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_fssm_ad_hyperparam.py)

当前字体：`['Times New Roman']` serif。替换为 `apply_thesis_font()`。

#### [MODIFY] [gen_fssm_ad_radar.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_fssm_ad_radar.py)

当前字体：`['STSong', 'Songti SC', 'SimSun', 'Arial Unicode MS']`（sans-serif）。替换为 `apply_thesis_font()`，改为 serif 系列。

#### [MODIFY] [gen_freq_patching_module.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_freq_patching_module.py)

当前字体：`['STSong', 'Songti SC', 'SimSun']` sans-serif + STIX。替换为 `apply_thesis_font()`。

---

### 统一字体：预测可视化（1 个脚本）

#### [MODIFY] [generate_simulated_vis.py](file:///Users/wuziao/PycharmProjects/SAMBA/generate_simulated_vis.py)

当前无字体配置（使用 matplotlib 默认）。添加 `apply_thesis_font()` 统一字体。

---

## Verification Plan

### Automated Tests

1. 逐个运行所有修改过的脚本，确认无报错且 PDF/SVG 正确生成
2. 确认被删除的 3 个脚本已不存在

### Manual Verification

1. 编译论文 `main.tex`，用户查看最终 PDF 中每张图的字体一致性
2. 确认 5 张用户手动画的图未受影响
3. 用户根据 PDF 效果决定后续是否需要中文化或调整字号


updateAtTime: 2026/4/25 16:16:56

planId: c749df10-788a-4098-acbd-ee7e5297f0a8