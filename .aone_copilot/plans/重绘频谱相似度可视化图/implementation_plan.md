### 重绘频谱相似度可视化图 ###
将第三章的频谱相似度热力图从单一红色方块样式重绘为 Figure 7 风格的三合一布局：上左展示 ETTh1 的 7 通道原始波形，上右展示稀疏化后的 7×7 频谱相似度矩阵（深蓝色系+标注数值），下方展示 7 个通道的 FFT 幅度谱。

# 重绘频谱相似度可视化图

## Proposed Changes

### 可视化脚本

#### [NEW] gen_spectral_similarity_vis.py(file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_spectral_similarity_vis.py)

生成三合一布局的频谱相似度可视化图，参考 Figure 7 风格。

**布局设计**（2 行，上方 1:1，下方 7 列）：
- **上左**：ETTh1 的 7 通道原始时间序列波形（取测试集的一个 sample，96 个时间步），每通道不同颜色
- **上右**：7×7 稀疏频谱相似度矩阵，深蓝色系 colormap（Blues），格子内标注数值，保留 3 位小数。使用稀疏化处理：对每行仅保留 top-3 的相似度值（含自身），其余置零，类似 Masked Attention Matrix
- **下方**：7 个子图，每个子图展示一个通道的 rFFT 幅度谱（Amplitude vs Frequency），用对应通道颜色绘制

**数据来源**：直接读取 `dataset/ETTh1.csv`，取测试集的一个 sample（96 个时间步），不依赖模型 checkpoint。

**稀疏化逻辑**：
1. 对 7 个通道分别做 rFFT，取幅度谱
2. L2 归一化后计算余弦相似度矩阵（7×7）
3. 对每行保留 top-3 值（含对角线自身），其余置零
4. 对矩阵做行归一化（softmax），使每行和为 1

**配色**：
- 波形：7 种可区分的颜色（蓝、橙、绿、红、紫、灰、粉）
- 矩阵：`Blues` colormap（深蓝色系），与参考图一致
- 频谱：与各通道波形同色

**变量名标签**：C1-C7（对应 HUFL, HULL, MUFL, MULL, LUFL, LULL, OT），在矩阵的轴标签上使用 C1-C7，在频谱子图标题中显示完整变量名。

**输出**：`spectral_similarity_vis.pdf` 和 `.svg`

---

### LaTeX 修改

#### [MODIFY] chapter3.tex(file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

替换原有 figure 环境（第 507-511 行），将图片引用从 `../vis_output/spectral_heatmap/ETTh1_pl96_averaged_10samples` 更换为 `figures/content/spectral_similarity_vis`，并更新 caption 描述以匹配三合一布局内容。同时更新引导文字（第 503 行起），适应新图的信息量。

> [!NOTE]
> 图的位置保持不变，仍在消融实验"频谱相似度聚合的作用"段落中，用于解释 w/o Spectral 变体性能下降的原因。三合一布局提供了更完整的证据链：原始波形 → FFT 频谱 → 频谱相似度矩阵。

---

## Verification Plan

### Automated Tests
- 运行 `python3 gen_spectral_similarity_vis.py`，确认生成 PDF 无报错
- 运行 `latexmk -xelatex main.tex`，确认编译无错误

### Manual Verification
- 用户检查 PDF 中三合一图的视觉效果、配色、数值标注和排版


updateAtTime: 2026/4/22 21:10:50

planId: 