### 频域分片可视化图 ###
将第四章的频域分片可视化图改为「频域分片 vs 时域分片」的对比图，左右两列展示同一段 PSM 数据经两种分片方式处理后的差异，突出频域分片的独特优势。替换当前已插入的图。

# 频域分片可视化图（修订版）

## Proposed Changes

### 可视化脚本

#### [MODIFY] gen_freq_patching_vis.py(file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/figures/content/gen_freq_patching_vis.py)

重写为「时域分片 vs 频域分片」对比图。

**布局设计**（2 列 × 2 行）：
- **左上**：PSM 代表通道的原始时间序列波形（96 时间步），用彩色阴影带标注时域 Patch 的划分边界（Patch 长度 16, 步长 8），标题 "Time-domain Patching"
- **右上**：同一通道的 FFT 幅度谱，用彩色阴影带标注频带 Patch 的划分边界（P=16, S_p=8），标题 "Frequency-domain Patching"
- **左下**：展示时域分片后的 6 个代表性 Patch 的子图（每个小图显示该 Patch 内的时域波形片段），标题 "Time Patches"
- **右下**：展示频域分片后的 6 个代表性 Patch 的子图（每个小图显示该频带 Patch 内的频谱片段），标题 "Frequency Band Patches"
- **中间**：用箭头连接上下，标注 "Patching" 过程

**核心对比点**：
- 时域 Patch 内容看起来都很相似（都是波形片段，局部模式重复）
- 频域 Patch 内容差异明显（低频 Patch 能量集中，高频 Patch 能量稀疏），包含更丰富的结构性信息

**配色**：
- 时域 Patch 阴影：交替橙/浅橙
- 频域 Patch 阴影：交替蓝/浅蓝
- 左列整体偏暖色调，右列偏冷色调，形成视觉对比

---

### LaTeX 修改

#### [MODIFY] chapter4.tex(file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

更新 figure 环境的 caption 和引导文字，匹配新的对比图内容。

---

## Verification Plan

### Automated Tests
- 运行 `python3 gen_freq_patching_vis.py`，确认生成 PDF 无报错
- 运行 `latexmk -xelatex main.tex`，确认编译无错误

### Manual Verification
- 用户检查 PDF 中对比图的视觉效果和排版


updateAtTime: 2026/4/23 10:26:13

planId:  