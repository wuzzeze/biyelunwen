### 重绘频域分片模块结构图 ###
删除旧的频域分片与 Fourier-KAN 投影模块结构图相关文件，根据代码模型使用 matplotlib 脚本重新绘制，同时输出 SVG 和 PDF，并编译 LaTeX 验证。


# 重绘频域分片与 Fourier-KAN 投影模块结构图

## Proposed Changes

### 清理旧文件

#### [DELETE] [freq_patching_module.pdf](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/freq_patching_module.pdf)
#### [DELETE] [freq_patching_module.svg](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/freq_patching_module.svg)
#### [DELETE] [freq_patching_module_gen.svg](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/freq_patching_module_gen.svg)
#### [DELETE] [gen_freq_patching_module_cn.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_freq_patching_module_cn.py)
#### [DELETE] [new_gen_freq_patching_module_cn.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/new_gen_freq_patching_module_cn.py)

删除所有旧的频域分片模块图相关文件（svg、pdf、生成脚本）。

---

### 新建生成脚本

#### [NEW] [gen_freq_patching_module.py](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_freq_patching_module.py)

使用 matplotlib 绘制频域分片与 Fourier-KAN 投影模块结构图，风格与 `gen_fssm_ad_architecture.py` 保持一致（相同的配色方案、字体配置、绘图辅助函数）。

**图的整体布局**：左右两部分结构

- **左半部分：FrequencyPatching 数据流**（自上而下）
  1. 输入 `x ∈ R^{N×T}`（时域信号波形示意）
  2. FFT 变换模块
  3. 实部 `X_real ∈ R^{N×T}` + 虚部 `X_imag ∈ R^{N×T}`（频域频谱示意）
  4. Unfold 滑动窗口分片
  5. 实部 Patches `[N, L, p]` + 虚部 Patches `[N, L, p]`
  6. 拼接 → `[N, L, 2p]`
  7. 重排 → `[L, N, 2p]`

- **右半部分：FourierKANProjection 数据流**（自上而下）
  1. 输入 `[L, N, 2p]`（从左半部分连接过来）
  2. 分为两个并行分支：
     - 线性分支：`Linear(2p → D)` → `h_linear [L, N, D]`
     - Fourier 分支：`x/scale` → `φ(x) = [sin(2πfx), cos(2πfx)]` → `[L, N, 2F·2p]` → `V: Linear(2F·2p → r)` → `U: Linear(r → D)` → `h_fourier [L, N, D]`
  3. 融合（相加）→ `h [L, N, D]`
  4. 输出 `E ∈ R^{L×N×D}`

**配色方案**（与主架构图一致）：
- FFT/频域操作：蓝色系 `#dae8fc / #6c8ebf`
- 分片操作：橙色系 `#fff2cc / #d6b656`
- Fourier-KAN 投影：紫色系 `#e1d5e7 / #9673a6`
- 线性分支：灰色系 `#f5f5f5 / #666666`
- 输出：绿色系 `#d5e8d4 / #82b366`

**输出文件**：
- SVG: `freq_patching_module.svg`（方便手动修改）
- PDF: `freq_patching_module.pdf`（论文引用）

---

### LaTeX 编译验证

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

无需修改内容，chapter4.tex 第87行已引用 `freq_patching_module.pdf`，只需确保新生成的 PDF 文件名一致即可。编译验证论文无错误。

## Verification Plan

### Automated Tests
- 运行 `python gen_freq_patching_module.py` 确认无报错，生成 SVG 和 PDF
- 运行 `latexmk -xelatex -interaction=nonstopmode -halt-on-error main.tex` 确认编译通过

### Manual Verification
- 用户在 draw.io 或浏览器中打开 SVG 文件检查布局，可手动微调
- 用户检查论文 PDF 中图4-2的显示效果


updateAtTime: 2026/4/21 17:27:49

planId: 