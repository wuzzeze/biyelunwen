### 答辩PPT制作 ###
基于东南大学89页答辩模板，为《面向多变量时间序列的预测与预测驱动异常检测方法研究》硕士论文制作15-20分钟答辩PPT，复用论文现成图，吸收scientific-slides答辩方法论，附完整口播逐字稿、演讲者备注和答辩问答。


# 硕士论文答辩 PPT 制作方案

为《面向多变量时间序列的预测与预测驱动异常检测方法研究》制作一套 **15-20 分钟、约 22 页、可编辑的 `.pptx` 答辩演示文稿**，基于东南大学官方答辩模板填充，复用论文现成图表，并配套完整口播逐字稿、演讲者备注与答辩预测问答。

## 核心决策（已与用户确认）

- **制作方式**：基于 `东南大学.pptx`（89 页官方答辩模板）做模板填充，保留校徽/配色/版式（`pptx` skill 工作流二）
- **不依赖 AI 生成**：不使用 `scientific-slides`/`scientific-schematics` 的 OpenRouter AI 脚本（环境无 API Key），仅吸收其**答辩方法论**
- **图片来源**：全部复用论文 `figures/content/` 下现成图（架构图、雷达图、可视化、系统截图），不重画
- **数据来源**：一切以论文 `chapters/*.tex` 原文为准，代码不一致时以论文为准
- **交付格式**：可编辑 `.pptx` + 配套 Markdown 文档（逐字稿/备注/问答）

> [!IMPORTANT]
> 答辩侧重按学术惯例：**两个模型（TSSM + FSSM-AD）为主体（占比约 55%），系统为辅（约 15%）**。遵循 scientific-slides 时间分配：引言 15-20%、方法+结果 60%、结论 5%。

## 答辩方法论（吸收自 scientific-slides）

| 维度 | 规范 | 应用 |
|------|------|------|
| 时间分配 | Results 占 40-50%，Intro 15-20%，Conclusion 5% | 22 页中两模型实验占 8-9 页 |
| 节奏（15-18min） | 3-4min 完成引言，7-8min 过半，12-13min 进结论 | 讲稿标注时间检查点 |
| 每页文字 | 3-4 个要点，每点尽量精简，标题大字号 | 填充时控制文字量 |
| 视觉优先 | 每页至少 1 个强视觉元素 | 优先用论文图，避免纯文字页 |

## 页面规划（约 22 页，对应 15-20 分钟）

| 页 | 内容 | 模板源页(索引) | 复用图片 | 时长 |
|----|------|--------------|---------|------|
| 1 | 封面：论文标题/姓名/导师/答辩日期 | 0 | — | 0.5min |
| 2 | 目录（研究背景/两个模型/系统/总结） | 1 | — | 0.3min |
| 3 | 分隔页：研究背景与意义 | 2 | — | — |
| 4 | 研究背景：四大应用场景 + IoT 数据爆发 | 7-11 类 | — | 1min |
| 5 | 研究现状与挑战：技术演进 + 四大问题 | 13/29 类 | — | 1.5min |
| 6 | 研究内容：四大问题↔三大贡献对照 | 13 论文结构 | thesis_structure.pdf | 1min |
| 7 | 分隔页：TSSM 多变量时间序列预测 | 14 | — | — |
| 8 | TSSM 研究动机（维度纠缠/模式异质/变量噪声） | 24/26 图文 | — | 1min |
| 9 | TSSM 整体架构（双分支并行） | 24 图文 | tssm_framework.pdf | 1.5min |
| 10 | TDE 时间分解编码器 | 25 图文 | tde_architecture.pdf | 1min |
| 11 | SSE 频谱相似度编码器 | 26 图文 | sse_architecture.pdf, spectral_similarity_vis.pdf | 1.5min |
| 12 | TSSM 主实验结果（雷达图 + 关键数据） | 30/36 图表 | tssm_radar.pdf | 1.5min |
| 13 | TSSM 消融+效率+可视化 | 37/43 图表 | lookback_analysis.pdf, Weather_96_combined.pdf | 1.5min |
| 14 | 分隔页：FSSM-AD 预测驱动异常检测 | 14 | — | — |
| 15 | FSSM-AD 研究动机（频域+预测驱动） | 24/26 图文 | freq_patching_vis.pdf | 1min |
| 16 | FSSM-AD 整体架构（五大机制） | 24 图文 | fssm_ad_architecture.pdf | 1.5min |
| 17 | 核心机制：CFM + GST + 双域评分 | 29 层次 | dual_score_vis.pdf | 1.5min |
| 18 | FSSM-AD 主实验结果 | 30/36 图表 | fssm_ad_radar.pdf | 1.5min |
| 19 | FSSM-AD 消融+效率+异常可视化 | 37 图表 | anomaly_detection_vis.pdf | 1min |
| 20 | 分隔页 + 系统设计与实现 | 14 | system_architecture.pdf | 1.5min |
| 21 | 系统功能展示（界面截图拼图） | 24/26 图文 | 5_dashboard/5_train_monitor/5_predict/5_anomaly.jpg | 1min |
| 22 | 总结与展望（三大贡献 + 未来方向） | 35 | — | 1min |
| 23 | 致谢页（感谢评委） | 48 | — | 0.3min |

> [!NOTE]
> 模板源页索引为参考，实际填充时通过 `inventory.py` 提取真实文本框结构后精确映射。分隔页（章节大标题页）复用模板的 `止于至善` 系列分隔页。

## 制作技术流程（pptx skill 工作流二）

**环境**：`SKILL_DIR="$HOME/.aone_copilot/skills/pptx"`，依赖 `python-pptx`、`libreoffice`（已确认 macOS）

### 阶段 A：模板分析与选页
1. `inventory.py` 提取 `东南大学.pptx` 全部文本框结构 → `template-inventory.json`
2. `thumbnail.py` 生成模板缩略图网格，人工核对版式（已初步完成）
3. 编写 `template-inventory.md`：标注每个候选版式页的用途

### 阶段 B：内容映射与重排
4. 设计 `outline.md`：22 页内容 → 模板页索引映射
5. `rearrange.py` 按映射索引复制/重排，生成 `working.pptx`

### 阶段 C：文本替换 + 图片插入
6. `inventory.py working.pptx text-inventory.json` 提取待填文本框
7. 编写 `replacement-text.json`：填入论文提炼的标题/要点（数据以论文为准）
8. `replace.py` 应用文本替换 → `output_text.pptx`
9. 编写 `insert_figures.py`（python-pptx）：将 `figures/content/` 下 PDF 图转 PNG 后按页插入（PDF 需 `pdftoppm` 转图）

### 阶段 D：视觉验证与迭代
10. `thumbnail.py output.pptx` 生成缩略图，逐页核对：文字溢出/图文重叠/对比度
11. 修正问题，重新生成，直至干净
12. `validate_presentation.py`（来自 scientific-slides）校验页数/时长匹配（吸收方法论，脚本不依赖 API）

### 阶段 E：演讲者备注 + 配套文档
13. `add_notes.py`（python-pptx `slide.notes_slide`）为每页写入精简演讲者备注
14. 产出 `答辩讲稿.md`：逐页完整口播逐字稿（15-20min 配速，标注时间检查点）
15. 产出 `答辩问答.md`：结合盲审意见的预测问题与回答

## 答辩问答准备（结合盲审意见）

> [!WARNING]
> 盲审已点出的核心短板必须在问答中准备好防守，这是答辩成败关键。

| 盲审质疑 | 防守要点 |
|---------|---------|
| 实验仅单 seed（2021）、无误差棒 | 承认局限，说明算力约束；强调多数据集一致领先趋势；展示未来计划补多 seed |
| 异常检测阈值可能 test-set leakage | 说明采用 Point-Adjust 协议同行通用；准备盲阈值结果口径 |
| 创新偏组合式、与 [66] Fourier-KAN-Mamba 重合 | 明确区分：本文 CFM 能量感知融合 + 双域评分 + GST 是原创；[66] 仅用 Fourier-KAN |
| 表3.4 ETTh1/ETTh2 数值疑似重复 | 核对论文最终版数据；若已修订则以论文为准说明 |
| 系统章节性能测试单薄 | 坦诚定位为研究原型，未做规模化压测 |

## 涉及的关键文件与目录

- 模板：`SEUThesisLatexTemplate-master/东南大学.pptx`
- 论文章节：`SEUThesisLatexTemplate-master/chapters/chapter{1-6}.tex`
- 图片：`SEUThesisLatexTemplate-master/figures/content/*.{pdf,jpg}`
- 盲审意见：`SEUThesisLatexTemplate-master/yijian.md`
- pptx skill：`~/.aone_copilot/skills/pptx/`（scripts: inventory/rearrange/replace/thumbnail）
- 输出目录：`SEUThesisLatexTemplate-master/答辩材料/`（新建）

## Verification Plan

### Automated
- `python "$SKILL_DIR/scripts/thumbnail.py" 答辩.pptx thumbnails --cols 4` 生成缩略图，逐页视觉核对
- `python3 -c "from pptx import Presentation; p=Presentation('答辩.pptx'); print(len(p.slides))"` 验证页数=22-23
- 验证每页演讲者备注非空、图片插入无错位
- LibreOffice 转 PDF 验证可正常打开渲染

### Manual（需用户验证）
- 用户在 PowerPoint/WPS 打开 `.pptx`，确认校徽/配色/版式正常、文字无溢出、图片清晰
- 用户按 `答辩讲稿.md` 试讲一遍，确认时长落在 15-20 分钟
- 用户核对所有数据与论文一致（以论文为准）


updateAtTime: 2026/5/30 23:53:20

planId: 2aff2b43-003c-4423-95cd-12ac090a3ce3