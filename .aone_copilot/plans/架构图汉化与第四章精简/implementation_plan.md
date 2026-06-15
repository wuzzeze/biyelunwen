### 架构图汉化与第四章精简 ###
将FSSM-AD架构图（SVG+PDF）全部汉化为中文，并精简第四章第一节研究动机（去掉3个subsection，压缩为类似第三章的简短格式）。

# 架构图汉化与第四章第一节精简

## Proposed Changes

### 架构图汉化

#### [MODIFY] [fssm_ad_architecture.svg](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/fssm_ad_architecture.svg)

将SVG中所有英文文字替换为中文：

**中间主流程（7个模块）：**
- `Input X ∈ R` → `输入 X ∈ R`
- `Instance Norm & FFT Patching` → `实例归一化与FFT分片`
- `Fourier-KAN Projection` → `Fourier-KAN 投影`
- `Energy-Aware / Channel Fusion (CFM)` → `能量感知 / 通道融合 (CFM)`
- `Mamba Encoder / (Selective SSM)` → `Mamba 编码器 /（选择性SSM）`
- `Gated Sharpening Temperature` → `门控锐化温度`
- `Prediction Head / & iFFT & DeNorm` → `预测头 / 与iFFT反归一化`
- `Dual-Domain / Anomaly Score` → `双域 / 异常评分`
- `Anomaly Score S(t)` → `异常分数 S(t)`

**左侧CFM展开：**
- `Energy-Aware Channel Fusion Module (CFM)` → `能量感知通道融合模块 (CFM)`
- `Input: Z ∈ R` → `输入: Z ∈ R`
- `Norm` → `归一化`
- `Energy Projection` → `能量投影`
- `Mask Generator` → `掩码生成器`
- `Energy Modulation` → `能量调制`
- `Masked Attention (Q, K, V)` → `掩码注意力 (Q, K, V)`
- `Softmax` → 保持不变
- `Add & LayerNorm` → `残差与层归一化`
- `Mask M` → `掩码 M`

**右侧数据维度：**
- `Time domain` → `时域`
- `Freq domain` → `频域`
- `Real` → `实部`
- `Imag` → `虚部`
- `Projection` → `投影`
- `Freq-Pred` → `频域预测`
- `Time-Pred` → `时域预测`
- `iFFT` → 保持不变

---

#### [MODIFY] [gen_fssm_ad_architecture.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_fssm_ad_architecture.py)

同步更新Python生成脚本中的所有英文文字为中文，然后重新运行生成PDF。

---

### 第四章第一节精简

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

将第4-55行的研究动机从当前的"1个section + 3个subsection（52行）"精简为类似第三章的"1个section无subsection（约20行）"格式：

- 删除 `\subsection{基于预测的异常检测范式}`（第14行）及其详细内容（公式、局限性分析）
- 删除 `\subsection{频域特征在异常检测中的作用}`（第34行）及其详细内容
- 删除 `\subsection{本章研究目标}`（第43行）
- 将三个subsection的核心要点压缩到研究动机section的3-4段话中，保留贡献点列表

> [!IMPORTANT]
> 4.1.1中的预测范式公式(eq:pred_score)需要保留，因为后续双域异常评分小节会引用它。但可以将其简化为一句话+公式的形式，不需要详细展开。

## Verification Plan

### Automated Tests
- 运行 `gen_fssm_ad_architecture.py` 重新生成PDF
- 运行 `latexmk -xelatex` 编译LaTeX验证无语法错误


updateAtTime: 2026/4/21 15:35:33

planId: 