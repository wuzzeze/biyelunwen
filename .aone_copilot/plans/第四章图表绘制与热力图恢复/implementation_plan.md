
# 第四章图表绘制与热力图恢复

## Proposed Changes

### Plan 1: 绘制第四章缺失的模型结构图

第四章共有 4 个 `\fbox` 占位图，其中 2 个为模型结构图（可绘制），2 个为实验可视化图（需运行模型生成数据，本次不处理）。

> [!IMPORTANT]
> 已有 `fssm_ad_architecture.pdf`（151KB）和 `freq_patching_module.pdf`（131KB）两个文件存在于 `figures/content/` 目录下，但 chapter4.tex 中仍使用 `\fbox` 占位而非引用这些文件，说明这些图片质量不满足要求，需要重新绘制。

#### 需要绘制的图表

| 序号 | 图表 | label | 说明 |
|------|------|-------|------|
| 1 | FSSM-AD 整体架构图 | `fig:fssm_ad_architecture` | 展示完整数据流：RevIN → FFT+频域分片 → Fourier-KAN → 能量感知通道融合 → Mamba编码器 → 门控锐化 → 重构头+iFFT → RevIN反归一化 → 双域异常评分 |
| 2 | 频域分片与 Fourier-KAN 投影模块结构图 | `fig:freq_patching` | 展示：时域信号 → FFT → 实部/虚部拼接 → 滑动窗口分片 → Fourier-KAN投影（cos/sin基函数） → 频带嵌入 |

#### 不处理的图表（需实验数据）

| 序号 | 图表 | label | 原因 |
|------|------|-------|------|
| 3 | 异常区间标注可视化 | `fig:anomaly_detection_vis` | 需要运行 FSSM-AD 模型在 PSM/MSL 数据集上推理，获取预测结果后用 matplotlib 绘制 |
| 4 | 双域评分曲线可视化 | `fig:dual_score_vis` | 需要运行模型获取时域误差和频域能量分数后用 matplotlib 绘制 |

> [!WARNING]
> 图3和图4是实验可视化图，需要实际运行模型并获取推理结果才能绘制。如果用户希望生成模拟数据来绘制示意图，请在确认计划时说明。

---

#### [NEW] [fssm_ad_architecture.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/fssm_ad_architecture.drawio)

使用 drawio-skill 绘制 FSSM-AD 整体架构图。采用上下分层布局，展示完整的数据流和维度变化：

```
输入 [B,T,N]
    ↓
RevIN 归一化
    ↓
FFT + 频域分片 → [B,L,N,2p]
    ↓
Fourier-KAN 投影 → [B,L,N,d]
    ↓
能量感知通道融合 (×2) → [B*L,N,d] + energy_scores
    ↓
Mamba 编码器 (×3) → [B*N,L,d]
    ↓
门控锐化温度 (GST)
    ↓
重构头 (iFFT) → [B,N,T]
    ↓
RevIN 反归一化
    ↓
输出 [B,T,N] + 双域异常评分
```

绘制完成后导出为 PDF，替换现有的 `fssm_ad_architecture.pdf`。

#### [NEW] [freq_patching_module.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/freq_patching_module.drawio)

使用 drawio-skill 绘制频域分片与 Fourier-KAN 投影模块结构图。采用左右流向布局：

```
时域信号 x ∈ R^T
    → FFT → X_f ∈ C^T
    → Re/Im 拼接 → X_ri ∈ R^{2T}
    → 滑动窗口分片 (P, S_p) → L 个频带 Patch
    → Fourier-KAN (cos/sin 基函数) → 频带嵌入 e_l ∈ R^D
```

绘制完成后导出为 PDF，替换现有的 `freq_patching_module.pdf`。

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

将 2 个 `\fbox` 占位替换为 `\includegraphics` 引用实际的 PDF 图片文件：
- `fig:fssm_ad_architecture`：替换为 `\includegraphics[width=0.85\textwidth]{figures/content/fssm_ad_architecture.pdf}`
- `fig:freq_patching`：替换为 `\includegraphics[width=0.85\textwidth]{figures/content/freq_patching_module.pdf}`

---

### Plan 2: 热力图查找结果

> [!NOTE]
> 经过全面搜索，**未找到被注释掉的热力图**：
> - 在所有 `.tex` 文件中搜索 `heatmap`、`热力`、`heat` — 0 个结果
> - 搜索被注释掉的 `\includegraphics` 和 `\begin{figure}` — 0 个结果
> - 结论：不存在被注释掉的热力图代码，用户可能记错了。无需执行任何操作。

---

### Plan 3: 异常检测领域调研报告（本次不执行）

> [!IMPORTANT]
> 根据用户要求，任务3（撰写详细的异常检测领域调研报告）将作为单独的计划，在后续对话中执行。报告将包含：研究背景、研究现状、问题定义、范式、数据集、指标、SOTA、基线模型、我们的模型解决的问题、来源、优势、结构、数据流图等 13 个要点。

---

#### [MODIFY] [AGENT.md](file:///Users/wuziao/PycharmProjects/SAMBA/AGENT.md)

更新变更日志，记录本次图表绘制工作。

## Verification Plan

### Manual Verification
- 在 draw.io 桌面版或 app.diagrams.net 中打开 `.drawio` 文件，确认图表内容正确、布局清晰
- 导出 PDF 后在论文中查看效果
- 编译 LaTeX 确认图片正确显示：`cd SEUThesisLatexTemplate-master && xelatex main.tex`


---
生成时间: 2026/4/17 15:26:29
planId: 
plan_status: review