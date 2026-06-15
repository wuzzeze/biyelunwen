### thesis-review-and-polish ###
修复3个表格的竖线问题使其符合标准三线表规范，并分析图表缺口提出补充建议。


# 论文三线表竖线修复与图表补充

## 调研结论

### 1. 三线表竖线问题

标准三线表规范要求：**不使用竖线 `|`**，只使用 `\toprule`、`\midrule`、`\bottomrule` 三条横线。当前有 3 个表格的列定义中包含竖线：

| 文件 | 行号 | Label | 竖线数量 |
|------|------|-------|---------|
| chapter3.tex | 336 | `tab:tssm_main_results` | 20 |
| chapter3.tex | 465 | `tab:tssm_ablation_results` | 8 |
| chapter4.tex | 348 | `tab:fssm_ad_main_results` | 10 |

> [!NOTE]
> 其余 16 个表格（chapter3 的 3 个、chapter4 的 3 个、chapter5 的 7 个）均无竖线，已符合规范。

### 2. 图表数量统计

| 章节 | 图 | 表 | 公式 | 问题 |
|------|:--:|:--:|:----:|------|
| chapter1（绪论） | 0 | 0 | 0 | 缺少研究技术路线图 |
| chapter2（理论基础） | 0 | 0 | 27 | 27个公式但0张图，纯公式堆砌 |
| chapter3（TSSM） | 6 | 6 | 18 | 基本充足 |
| chapter4（FSSM-AD） | 4 | 6 | 18 | 基本充足 |
| chapter5（系统设计） | 14 | 7 | 0 | 充足 |
| chapter6（总结） | 0 | 0 | 0 | 正常 |
| **合计** | **24** | **19** | **63** | — |

> [!IMPORTANT]
> 对比参考论文：胡昱论文 106 页 50 图 16 表，李颖论文 77 页 24 图 7 表。本文表的数量（19）已超过参考论文，但图的数量（24）偏少，主要缺口在 chapter1（0图）和 chapter2（0图）。

## Proposed Changes

### 1. 三线表竖线修复

#### [MODIFY] [chapter3.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter3.tex)

**表 `tab:tssm_main_results`（第 336 行）**：

```diff
- \begin{tabular}{cc|cc|cc|cc|cc|cc|cc|cc|cc|cc|cc}
+ \begin{tabular}{cccccccccccccccccccccc}
```

去掉列定义中所有 `|`，使用 `@{\hspace{4pt}}` 或适当的 `\tabcolsep` 来保持列间距的视觉分隔。

**表 `tab:tssm_ablation_results`（第 465 行）**：

```diff
- \begin{tabular}{l|cc|cc|cc|cc}
+ \begin{tabular}{lcccccccc}
```

#### [MODIFY] [chapter4.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter4.tex)

**表 `tab:fssm_ad_main_results`（第 348 行）**：

```diff
- \begin{tabular}{l|ccc|ccc|ccc|ccc|ccc}
+ \begin{tabular}{lccccccccccccccc}
```

---

### 2. 图表补充建议（仅建议，不在本次执行范围内）

> [!NOTE]
> 以下为图表补充建议，供用户决定是否在后续执行。

**P0 优先级（强烈建议）**：
- chapter1：增加 1 张研究技术路线图（展示问题定义 → TSSM → FSSM-AD → 系统实现的整体路线）
- chapter2：增加 2-3 张原理示意图（SSM/Mamba 模型结构图、序列分解示意图、傅里叶变换示意图）

**P1 优先级（建议）**：
- chapter1：增加 1 张论文组织结构图
- chapter1：增加 1 张研究方法分类对比表
- chapter2：增加 1 张 KAN vs MLP 结构对比图

**P2 优先级（可选）**：
- chapter3：恢复被注释掉的频谱相似度热力图
- chapter4：增加能量感知通道融合模块结构图

## Verification Plan

### Automated Tests
- `grep` 检查所有 tabular 列定义中是否还有 `|` 竖线
- 执行 `xelatex` 编译确认无错误

### Manual Verification
- 用户检查 PDF 中表格的视觉效果，确认列间距合理


updateAtTime: 2026/4/16 15:26:44

planId: 46b26567-666a-4f13-82d3-a72d2873734b