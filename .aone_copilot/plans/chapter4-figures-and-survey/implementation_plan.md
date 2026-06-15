### chapter4-figures-and-survey ###
重新规划：(1) 重新绘制被删除的 2 个结构图（FSSM-AD 整体架构图 + 频域分片模块图）+ 新增 3 个结构图（CFM、GST、双域评分），共 5 个 drawio 结构图，全部转 PDF 后插入 chapter4；(2) 将 fssm_ad_dataflow.drawio 转 PDF；(3) 定位热力图；(4) 扩充异常检测调研入门文档。实验可视化图保持占位不动。


# 第四章结构图重绘与异常检测调研文档完善

## User Review Required

> [!IMPORTANT]
> 用户已删除之前绘制的 `fssm_ad_architecture.drawio/.pdf` 和 `freq_patching_module.drawio/.pdf`（质量不佳），需要**全部重新绘制**。chapter4.tex 中的 `\includegraphics` 引用（第68行、第130行）保持不变，只需重新生成同名文件。

> [!WARNING]
> drawio 文件需要导出为 PDF 才能在 LaTeX 中使用。将检查 `drawio` CLI 是否可用，不可用则提示用户手动导出。

---

## Proposed Changes

### 子计划 A：第四章结构图绘制（共 5 个）

#### 图1（重绘）：FSSM-AD 整体架构图

- **引用位置**：chapter4.tex 第68行 `\includegraphics[width=0.85\textwidth]{figures/content/fssm_ad_architecture.pdf}`
- **内容**：完整的 FSSM-AD 模型架构，从输入到输出的五阶段流程
  - Stage 1: 输入 X [B,T,N] → RevIN 归一化
  - Stage 2: FFT → 频域分片（滑动窗口） → Fourier-KAN 投影 → 频带嵌入 E [B,L,N,D]
  - Stage 3: 能量感知通道融合 CFM（沿通道维度 N）→ 输出 energy_scores
  - Stage 4: Mamba 编码器 ×3（沿频带维度 L）→ GST 门控锐化
  - Stage 5: 重构头（Linear → iFFT → Flatten）→ RevIN 反归一化 → X̂
  - 双域异常评分：S_temp(MSE) + λ·S_energy → S(t)
- **改进方向**：布局更紧凑、层次更清晰、维度标注更准确、颜色分区更合理

#### [NEW] [fssm_ad_architecture.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/fssm_ad_architecture.drawio)

---

#### 图2（重绘）：频域分片与 Fourier-KAN 投影模块结构图

- **引用位置**：chapter4.tex 第130行 `\includegraphics[width=0.85\textwidth]{figures/content/freq_patching_module.pdf}`
- **内容**：FrequencyPatching + FourierKANProjection 的详细内部结构
  - 时域信号 x [T] → FFT → 复数频谱 X_f [T]
  - 实部/虚部分离 → 拼接 [Re;Im] → X_ri [2T]
  - 滑动窗口切分（size=P, stride=S_p）→ L 个频带 Patch [L, 2P]
  - Fourier-KAN 投影：W_in → cos/sin(2πF·z) → W_out → 频带嵌入 [L, D]
- **改进方向**：左右流向布局、频谱可视化示意、Patch 切分过程更直观

#### [NEW] [freq_patching_module.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/freq_patching_module.drawio)

---

#### 图3（新增）：能量感知通道融合模块（CFM）结构图

- **插入位置**：chapter4.tex 约第190行，公式 eq:energy_score 之后
- **内容**：CFM 的内部结构
  - 输入 Z [N,D] → 能量投影 → e [N,1]
  - e → 能量权重 w_e = σ(-e) → 能量掩码 M_energy
  - Z → 掩码生成器 → 基础掩码 M_base
  - M = M_base ⊙ M_energy ⊙ (1-I) + I
  - Q/K/V 投影 → 掩码多头注意力 → Z' [N,D]
  - 副产品输出：energy_score s_energy(l)

#### [NEW] [cfm_module.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/cfm_module.drawio)

---

#### 图4（新增）：门控锐化温度机制（GST）结构图

- **插入位置**：chapter4.tex 约第218行，公式 eq:amplitude_mod 之后
- **内容**：GST 的内部结构
  - 输入 z [L,D] → 均值中心化 (z - z̄) → 温度缩放 (/γ_z) → z'
  - z' → DWConv1D(kernel=5) → tanh → 门控信号 g_t
  - 输出 x_out = x ⊙ (1 + α·g_t)
  - 标注可学习参数 γ_z 和 α

#### [NEW] [gst_module.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gst_module.drawio)

---

#### 图5（新增）：双域异常评分机制结构图

- **插入位置**：chapter4.tex 约第247行，公式 eq:dual_score 之后
- **内容**：双域评分的融合流程
  - 上路：X, X̂ → MSE → S_temp(t) [时域重构误差]
  - 下路：energy_scores [L] → Interpolate(T) → S_energy(t) [频域能量分数]
  - 融合：S(t) = S_temp + λ·S_energy
  - 判定：S(t) > τ → ŷ_t ∈ {0,1}

#### [NEW] [dual_score_module.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/dual_score_module.drawio)

---

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

- 第68行、第130行：引用保持不变（重新生成同名 PDF 即可）
- 约第190行：新增 CFM 结构图的 figure 环境
- 约第218行：新增 GST 结构图的 figure 环境
- 约第247行：新增双域评分结构图的 figure 环境

---

### 子计划 B：已有 drawio 转 PDF

- `fssm_ad_dataflow.drawio` 已存在但缺少 PDF 导出（用于调研文档）
- 检查 drawio CLI 是否可用，批量导出所有 drawio 为 PDF

---

### 子计划 C：热力图定位与复制

热力图已找到：

| 文件 | 路径 |
|------|------|
| 单样本热力图 | `vis_output/spectral_heatmap/ETTh1_pl96_sample0.pdf` |
| 平均热力图 | `vis_output/spectral_heatmap/ETTh1_pl96_averaged_10samples.pdf` |

> [!NOTE]
> 这些是第三章 TSSM 的频谱相似度热力图。chapter3.tex 第487行有被注释的引用代码。将复制到 `figures/content/` 目录，由用户决定是否在 chapter3 中启用。

---

### 子计划 D：异常检测调研文档扩充

已有 `anomaly_detection_survey.tex`（315行），需扩充以下内容：

1. **存在的问题与挑战**（约80行）
2. **FSSM-AD 模型详解**（约200行）
3. **插图引用**：数据流图、四大范式对比图、TSSM vs FSSM-AD 对比图

#### [MODIFY] [anomaly_detection_survey.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/anomaly_detection_survey.tex)

#### [NEW] [paradigm_comparison.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/paradigm_comparison.drawio)

#### [NEW] [tssm_vs_fssm_ad.drawio](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/tssm_vs_fssm_ad.drawio)

---

## Verification Plan

### Automated Tests

```bash
# 检查 drawio CLI
which drawio || echo "drawio CLI not available"

# 批量导出 PDF（如 CLI 可用）
cd /Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content
for f in fssm_ad_architecture.drawio freq_patching_module.drawio cfm_module.drawio \
         gst_module.drawio dual_score_module.drawio fssm_ad_dataflow.drawio \
         paradigm_comparison.drawio tssm_vs_fssm_ad.drawio; do
  [ -f "$f" ] && drawio -x -f pdf -o "${f%.drawio}.pdf" "$f"
done

# 编译大论文
cd /Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master
xelatex -interaction=nonstopmode main.tex
bibtex main
xelatex -interaction=nonstopmode main.tex
xelatex -interaction=nonstopmode main.tex

# 编译调研文档
xelatex -interaction=nonstopmode anomaly_detection_survey.tex
xelatex -interaction=nonstopmode anomaly_detection_survey.tex
```

### Manual Verification

- 用 draw.io 桌面版打开 .drawio 文件确认图表质量和布局
- 检查 PDF 输出中结构图是否清晰、标注是否正确
- 审阅调研文档内容的准确性和完整性


updateAtTime: 2026/4/17 16:52:15

planId: fc77555c-61fc-4575-a2da-6597ac08109e