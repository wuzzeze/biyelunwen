# 论文结构图与正文描述一致性审查报告

**审查日期**：2026-04-26  
**审查范围**：图 3-1、图 3-2、图 3-3、图 4-1  
**参照文件**：`SEUThesisLatexTemplate-master/chapters/chapter3.tex`、`chapter4.tex`  
**代码验证**：`layers/dual_mamba_modules.py`、`layers/fssm_ad_modules.py`、`model/FSSM_AD.py`

---

## 审查结果总览

| 编号 | 图 | 问题 | 严重程度 | 类型 | 代码验证 |
|-----|-----|------|---------|------|---------|
| 1 | 图 3-1 | SSE 分支缺少 Patch Embedding | **高** | 图中遗漏关键模块 | 已确认代码中存在该步骤 |
| 2 | 图 3-3 | SSE 缺少 Patch Embedding | **高** | 图中遗漏关键模块 | 同上 |
| 3 | 图 3-3 | SoftMax 标注与正文 Gumbel-Softmax 描述不对应 | **中** | 代码/正文/图三方不一致 |已确认代码中 Gumbel-Softmax 未实际执行采样 |
| 4 | 图 4-1 | CFM 内部边界问题：归一化和残差连接画在 CFM 内部 | **中** | 图文边界不一致 | 已确认代码中归一化和残差在 CFM 外部 |
| 5 | 图 4-1 | "预测头与iFFT反归一化"合并标注 | **低** | 标注合并 | 已确认代码中三者独立 |
| 6 | 图 3-2 | 无问题 | — | — | — |

---

## 问题详细说明

### 问题 1/2（高严重度）：图 3-1 / 图 3-3 SSE 分支缺少 Patch Embedding

**现状**：  
- 图 3-1 右侧 SSE 分支数据流：`FFT → 马式距离 → 频谱相似度 → 软聚合 → Mamba → Layer Norm`
- 图 3-3 SSE 结构数据流：`FFT → 频谱归一化 → 马式距离 → SoftMax → 频谱相似度 → 软聚合 → Mamba → Layer Norm`
- **两张图中"软聚合"后直接进入 Mamba，均缺少 Patch Embedding 步骤**

**正文描述**（chapter3.tex 第 213-214 行）：
> "经过软聚合增强后的序列 X_out ∈ R^{N×L} 通过**与 TDE 相同结构的分片嵌入层**映射到高维特征空间，得到 E_var ∈ R^{N×J×D}。"

**代码验证**（`layers/dual_mamba_modules.py` 第 324、360-361 行）：
```python
# __init__ 中
self.patch_embedding = PatchEmbedding(patch_len, stride, d_model)

# forward 中
x = self.soft_aggregation(x, similarity)   # 软聚合
x = self.patch_embedding(x)                # Patch Embedding ← 确实存在
```

**结论**：图与正文/代码不一致。SSE 分支在软聚合后、Mamba 前确实有 Patch Embedding 层。

**修改建议**：
1. 在图 3-1 右侧 SSE 分支中，在"软聚合"和"Mamba"之间补充"Patch Embedding"模块（蓝色方框）
2. 在图 3-3 中，在"软聚合"和"Mamba"之间补充"Patch Embedding"模块

---

### 问题 3（中严重度）：图 3-3 SoftMax 标注 — 代码/正文/图三方不一致

**现状**：图 3-3 中马式距离后标注为"SoftMax"

**正文描述**（chapter3.tex）：
1. 公式 (3.8)：距离矩阵通过带温度缩放的 **Softmax** → 相似度矩阵 S
2. 第 200-201 行："利用 **Gumbel-Softmax** 采样机制实现可微分的稀疏软聚合"

**代码验证**：
- `SpectralSimilarity`（第 105-107 行）：使用 `dist_scaled = -dist / 10.0` + `F.softmax(dist_scaled, dim=-1)` ← 实际是普通 Softmax，且缩放因子硬编码为 10.0，而非正文公式 (3.8) 中的可学习温度参数 $\tau_s$
- `GumbelSoftmaxSampler`（第 114-134 行）：类存在，但 forward 中训练/推理时均**直接返回 probs（透传）**，未执行 Gumbel 采样

**三方对比**：

| 维度 | 描述 |
|-----|------|
| **图** | 标注"SoftMax"（一步） |
| **正文** | 描述为 Softmax + Gumbel-Softmax 两步 |
| **代码** | 实际只有 Softmax，Gumbel-Softmax 透传 |

**结论**：这是一个**三方不一致**的问题。核心矛盾在于正文声称使用了 Gumbel-Softmax 采样，但代码中并未真正执行。图中只标注"SoftMax"反而与代码实际行为一致。

**修改建议**（二选一）：
- **方案 A（改代码+改图）**：在 `GumbelSoftmaxSampler.forward()` 中恢复 Gumbel 采样逻辑，同时将图 3-3 中"SoftMax"拆分为"Softmax"和"Gumbel-Softmax"两个步骤
- **方案 B（改正文）**：将正文中"Gumbel-Softmax 采样"的描述弱化为"基于 Softmax 的软聚合"，保持图和代码不变

---

### 问题 4（中严重度）：图 4-1 CFM 内部结构边界问题

**现状**：图 4-1 左侧 CFM 详图中，底部有"归一化"模块，顶部有"残差与层归一化"模块，均画在 CFM 虚线框内部。

**正文描述**：chapter4.tex 公式 (4.5)-(4.9) 仅描述了 CFM 的四个核心步骤：
1. 能量投影（公式 4.5）
2. 掩码生成（公式 4.6）
3. 能量调制（公式 4.7-4.8）
4. 掩码注意力（公式 4.9）

正文**未**将归一化和残差连接描述为 CFM 的内部组件。

**代码验证**（`model/FSSM_AD.py` 第 205-211 行）：
```python
for cfm_layer, cfm_norm in zip(self.cfm_layers, self.cfm_norms):
    residual = x
    x_cfm, energy = cfm_layer(x)        # CFM 内部无归一化/残差
    x = cfm_norm(residual + x_cfm)       # 残差 + LayerNorm 在外部
```

`EnergyAwareChannelFusion` 类（`layers/fssm_ad_modules.py` 第 130-218 行）内部**不包含** LayerNorm 或残差连接。

**结论**：图中将归一化和残差画在 CFM 内部，与代码和正文不一致。

**修改建议**：将图 4-1 左侧 CFM 详图中的"归一化"（底部）和"残差与层归一化"（顶部）移出 CFM 的虚线边框，作为外部独立步骤展示。

---

### 问题 5（低严重度）：图 4-1 "预测头与iFFT反归一化"合并标注

**现状**：图 4-1 中间流程将"预测头"、"iFFT"、"反归一化"合并标注为一个模块。

**代码验证**（`model/FSSM_AD.py` 第 233-240 行）：
```python
# 7. 预测头
x_pred = self.head(x)           # 步骤 1：FlattenHead_AD（含 iFFT）
x_pred = x_pred.permute(0, 2, 1)

# 8. Instance Denormalization
x_pred = x_pred * stdev[...]     # 步骤 2：RevIN 反归一化
x_pred = x_pred + means[...]
```

**结论**：实际为两个独立步骤（预测头含 iFFT、RevIN 反归一化），合并标注不够精确但可接受。

**修改建议**：如果要精确，可拆分为"预测头(含iFFT)"和"RevIN 反归一化"两个独立模块。非必须修改。

---

## 图片源文件信息

| 图 | PDF 文件 | 可编辑源文件 |
|---|---------|-----------|
| 图 3-1 | `figures/content/tssm_framework.pdf` | **无**（仅 PDF） |
| 图 3-2 | `figures/content/tde_architecture.pdf` | **无**（仅 PDF） |
| 图 3-3 | `figures/content/sse_architecture.pdf` | **无**（仅 PDF） |
| 图 4-1 | `figures/content/fssm_ad_architecture.pdf` | 有 `.svg` 源文件 |

目录下存在 `演示文稿3.pptx`，可能为图 3-1/3-2/3-3 的制作工具。

---

## 待办操作清单（需人工执行）

1. **[高优先级]** 修改图 3-1：在 SSE 分支"软聚合"和"Mamba"之间补充"Patch Embedding"
2. **[高优先级]** 修改图 3-3：在"软聚合"和"Mamba"之间补充"Patch Embedding"
3. **[中优先级]** 决定问题 3 的修复方案（改代码/图 或 改正文），消除三方不一致
4. **[中优先级]** 修改图 4-1 左侧 CFM 详图：将归一化和残差移出 CFM 边框
5. **[低优先级]** 考虑拆分图 4-1 中"预测头与iFFT反归一化"的标注
6. 完成图片修改后，重新编译 LaTeX 验证显示效果
