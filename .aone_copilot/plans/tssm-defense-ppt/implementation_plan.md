### tssm-defense-ppt ###
基于东南大学开题报告 PPT 模板，为 TSSM 论文创建 5 分钟答辩 PPT（约 12 页），使用 pptx skill 工作流二（基于模板）+ python-pptx 图片插入。

# 基于东南大学模板创建 TSSM 答辩 PPT

## 背景

为论文《基于时频状态空间模型的多变量时间序列预测方法》(TSSM) 创建东南大学校庆研究生学术报告会答辩 PPT。答辩陈述时间约 5 分钟，使用开题报告 PPT 模板的设计风格。

## Proposed Changes

### 模板分析

模板文件：[吴子澳-开题报告.pptx](file:///Users/wuziao/PycharmProjects/SAMBA/xiaoqing_paper/吴子澳-开题报告.pptx)
- 幻灯片尺寸：13.3" x 7.5"（标准 16:9）
- 总页数：17 页
- 可用布局（19 种）：

| 布局索引 | 名称 | 占位符数 | 用途 |
|---------|------|---------|------|
| 0 | 封面幻灯片1 | 0 | 封面 |
| 1 | 目录页版式 | 0 | 目录 |
| 9 | 转场-长标题 | 0 | 章节分隔页 |
| 10 | 1_仅标题 | 2 | 标题+内容（主力布局） |
| 11 | 1横向图片 | 3 | 标题+文字+横向图片 |
| 14 | 2图片 | 4 | 标题+2张图片 |
| 15 | 4图片 | 6 | 标题+4张图片 |
| 17 | 结束页 幻灯片 | 1 | 致谢/结束 |

---

### 组件一：图片资源准备

将论文中的 PDF 图片转换为 PNG 格式，供 PPT 插入使用。

#### [NEW] convert_figures.py

编写 Python 脚本，使用 `pdf2image` 或 `Pillow` 将以下 PDF 图片转为高清 PNG：
- `tssm_framework.pdf` → `tssm_framework.png`（整体框架图）
- `tde_architecture.pdf` → `tde_architecture.png`（TDE 架构图）
- `sse_architecture.pdf` → `sse_architecture.png`（SSE 架构图）
- Weather/ETTh2/Traffic 各 6 张预测可视化图 → PNG

输出目录：`xiaoqing_paper/outputs/defense-ppt/figures/`

---

### 组件二：PPT 内容规划（12 页）

5 分钟答辩，每页约 25 秒，规划如下：

| 页码 | 内容 | 模板幻灯片索引 | 布局 | 时间 |
|------|------|--------------|------|------|
| 1 | 封面：论文标题、作者、学校 | 0 | 封面幻灯片1 | 10s |
| 2 | 目录：研究背景 / 方法 / 实验 / 结论 | 1 | 目录页版式 | 10s |
| 3 | 章节分隔：研究背景 | 2（转场） | 转场-长标题 | 5s |
| 4 | 研究背景与动机 | 3 | 1_仅标题 | 40s |
| 5 | 章节分隔：方法 | 5（转场） | 转场-长标题 | 5s |
| 6 | TSSM 整体框架 | 15 | 1横向图片 | 50s |
| 7 | TDE 时间分解编码器 | 15 | 1横向图片 | 40s |
| 8 | SSE 频谱相似度编码器 | 15 | 1横向图片 | 40s |
| 9 | 章节分隔：实验结果 | 12（转场） | 转场-长标题 | 5s |
| 10 | 主实验结果（精简表格） | 3 | 1_仅标题 | 40s |
| 11 | 消融实验 | 3 | 1_仅标题 | 30s |
| 12 | 可视化对比：Weather | 3 | 1_仅标题 | 20s |
| 13 | 可视化对比：ETTh2 | 3 | 1_仅标题 | 15s |
| 14 | 可视化对比：Traffic | 3 | 1_仅标题 | 15s |
| 15 | 结论与展望 | 3 | 1_仅标题 | 30s |
| 16 | 结束页：致谢 | 16 | 结束页 幻灯片 | 5s |

> [!NOTE]
> 模板幻灯片索引是 0-based，指从开题报告模板中选取的页面。转场页使用模板中已有的章节分隔页样式。

---

### 组件三：使用 rearrange.py 重排模板

```bash
SKILL_DIR="$HOME/.aone_copilot/skills/pptx"
python3 "$SKILL_DIR/scripts/rearrange.py" \
  "xiaoqing_paper/吴子澳-开题报告.pptx" \
  "xiaoqing_paper/outputs/defense-ppt/working.pptx" \
  0,1,2,3,5,15,15,15,12,3,3,3,3,3,3,16
```

从模板中选取 16 页并按答辩顺序排列。

---

### 组件四：文本替换

1. 使用 `inventory.py` 提取 working.pptx 的文本清单
2. 编写 `replacement-text.json`，填入答辩内容：
   - 封面：更新标题为 TSSM 论文标题、更新日期
   - 目录：更新章节名称
   - 各内容页：填入对应的论文内容要点
   - 结束页：更新致谢文字
3. 使用 `replace.py` 应用替换

---

### 组件五：图片插入

编写 Python 脚本 `insert_figures.py`，使用 python-pptx 向对应幻灯片插入图片：

| 幻灯片 | 插入图片 |
|--------|---------|
| 6 (TSSM框架) | tssm_framework.png |
| 7 (TDE) | tde_architecture.png |
| 8 (SSE) | sse_architecture.png |
| 12 (Weather可视化) | Weather_96_TSSM.png + Weather_96_iTransformer.png + ... |
| 13 (ETTh2可视化) | ETTh2_96_TSSM.png + ETTh2_96_iTransformer.png + ... |
| 14 (Traffic可视化) | Traffic_96_TSSM.png + Traffic_96_iTransformer.png + ... |

---

### 组件六：实验数据展示策略

**主实验结果**（第10页）：
- 精简为 4 个代表性数据集（Weather、ETTh2、ECL、Traffic）
- 只展示预测长度 96 的结果
- 用表格展示 TSSM vs Top-3 基线的 MSE/MAE 对比
- 红色加粗标记最优，蓝色下划线标记次优

**消融实验**（第11页）：
- 保留原论文的消融实验表格
- 4 个数据集 × 5 个消融变体
- 突出 Full Model 的最优性能

---

## Verification Plan

### Manual Verification
- 打开生成的 PPTX 文件，逐页检查：
  - 文字内容是否正确、无遗漏
  - 图片是否正确插入、位置合理
  - 模板风格是否保持一致
  - 整体页数和节奏是否适合 5 分钟答辩


updateAtTime: 2026/4/3 16:16:55

planId: 57701bf9-04fb-4383-a334-c822b7504215