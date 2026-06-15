### thesis-defense-pptx ###
基于现有东南大学答辩模板（89页），填充硕士论文《面向多变量时间序列的预测与预测驱动异常检测方法研究》内容，产出15-20分钟答辩用的完整PPT，并配套演讲者备注、逐页讲稿和答辩问答。一切内容以论文原文为准。

# 硕士论文答辩 PPT 制作方案

## 目标说明

为东南大学硕士论文《面向多变量时间序列的预测与预测驱动异常检测方法研究》制作 **15-20 分钟答辩用 PPT**，采用 pptx skill 的**工作流二（基于模板创建）**，复用目录下现成的东南大学答辩模板（`东南大学.pptx`，89 页，16:9，含校徽/松针绿金陵黄配色/规范版式），填充论文内容并配齐演讲者备注、逐页讲稿、答辩问答。

> [!IMPORTANT]
> **内容准则：一切以论文原文（`chapters/*.tex`）为准。** 当论文与实验代码描述不一致时，以论文为唯一依据。所有数值、模型机制、贡献表述均引自论文正文与表格。

## 关键事实（已调研确认）

- **模板结构**：`东南大学.pptx` 共 89 页。内容页 0-48（封面/目录/自我介绍/章节分隔/图文图表版式/参考文献/致谢），素材页 49-63，使用说明页 64-88。
- **模板可用版式页索引**（0-based，供 rearrange.py 复制）：
  - `0` 封面 | `1` 目录总览 | `2/12/14/30/35/46` 章节分隔页（蓝底大标题）
  - `7-11` 并列图示 | `13` 论文结构 | `15-23` 流程/时间轴 | `24-29` 图文并列 | `31-34` 层次关系
  - `36-39` 柱状图 | `40-43` 饼图/环形/折线图 | `44` 表格 | `47` 参考文献 | `48` 致谢页
- **论文三大贡献**：TSSM 预测（第3章）/ FSSM-AD 异常检测（第4章）/ 分析系统（第5章）。侧重：两模型为主，系统为辅。
- **可用图片**（`figures/content/`，已核实存在，避开 `_old` 后缀）：
  - 架构图：`tssm_framework.pdf` `tde_architecture.pdf` `sse_architecture.pdf` `fssm_ad_architecture.pdf`
  - 性能图：`tssm_radar.pdf` `fssm_ad_radar.pdf` `hyperparameter_sensitivity.pdf` `lookback_analysis.pdf` `fssm_ad_hyperparam.pdf`
  - 可视化：`Weather_96_combined.pdf` `Traffic_96_combined.pdf` `spectral_similarity_vis.pdf` `freq_patching_vis.pdf` `anomaly_detection_vis.pdf` `dual_score_vis.pdf`
  - 系统截图：`5_dashboard.jpg` `5_train_monitor.jpg` `5_predict.jpg` `5_anomaly.jpg` `5_compare_predict.jpg` 等 11 张 + `system_architecture.pdf`
  - 论文结构：`thesis_structure.pdf`
- **盲审核心意见**（用于答辩问答防守）：①单 seed 无误差棒 ②异常检测阈值可能 test-set leakage ③组合式创新、与 [66] Fourier-KAN-Mamba 定位重合 ④表3.4 存在 ETTh1/ETTh2 数值疑似重复 ⑤系统性能测试单薄。

---

## PPT 整体结构（目标 22-24 页，匹配 15-20 分钟）

| 序号 | 页面 | 内容要点 | 配图 | 模板源页 |
|------|------|----------|------|----------|
| 1 | 封面 | 论文标题/作者/导师/答辩信息 | 校徽 | 0 |
| 2 | 目录 | 研究背景→方法→实验→系统→总结 | — | 1 |
| 3 | 章节分隔：研究背景 | — | — | 2 |
| 4 | 研究背景与意义 | 四场景(金融/气象/工业/医疗)+预测与异常检测递进关系 | — | 24/26 |
| 5 | 研究现状与挑战 | 技术演进(RNN→Transformer→SSM)+四大问题↔三大贡献对照 | — | 31/34 |
| 6 | 章节分隔：TSSM 预测方法 | — | — | 12 |
| 7 | TSSM 研究动机 | 三大痛点(维度纠缠/时间异质/变量噪声) | — | 29 |
| 8 | TSSM 整体架构 | 双分支并行+门控融合 | `tssm_framework.pdf` | 24 |
| 9 | TDE + SSE 双编码器 | TDE时域分解、SSE频域稀疏聚合 | `tde_architecture.pdf`+`sse_architecture.pdf` | 25 |
| 10 | TSSM 主实验结果 | 4数据集SOTA(Weather0.227/ECL0.162/Traffic0.395/ETTm2) | `tssm_radar.pdf` | 24 |
| 11 | TSSM 消融与可视化 | 各模块贡献+频谱相似度可解释性 | `spectral_similarity_vis.pdf` | 25 |
| 12 | TSSM 效率与回看窗口 | 3.87M参数/显存38%+越长越强 | `lookback_analysis.pdf` | 26 |
| 13 | 章节分隔：FSSM-AD 异常检测 | — | — | 14 |
| 14 | FSSM-AD 研究动机 | 时域误差局限+频域价值+预测驱动 | — | 29 |
| 15 | FSSM-AD 整体架构 | 单通路频域+五大机制概览 | `fssm_ad_architecture.pdf` | 24 |
| 16 | 核心机制详解 | 频域分片/Fourier-KAN/CFM/GST/双域评分 | `freq_patching_vis.pdf` | 31 |
| 17 | FSSM-AD 主实验结果 | 20点中16项SOTA、Aff-F1/VUS-PR全优 | `fssm_ad_radar.pdf` | 24 |
| 18 | FSSM-AD 消融与可视化 | 双域评分互补、异常区间标注 | `dual_score_vis.pdf`+`anomaly_detection_vis.pdf` | 25 |
| 19 | 章节分隔：系统设计与实现 | — | — | 30 |
| 20 | 系统架构与展示 | 四层B/S+工厂模式9模型+界面截图 | `system_architecture.pdf`+`5_dashboard.jpg`等 | 24/27 |
| 21 | 章节分隔：总结与展望 | — | — | 35 |
| 22 | 工作总结 | 三大贡献回顾 | — | 31 |
| 23 | 未来展望 | 统一多任务框架/在线学习/工业部署 | — | 29 |
| 24 | 致谢页 | 感谢各位老师 | 校徽 | 48 |

> [!NOTE]
> 系统部分仅用 1 页（页 20），符合"两模型为主、系统为辅"的侧重。若现场时间紧张，页 11/12/18 可作为机动删减页。

---

## Proposed Changes

### 工作目录与产出物

所有产出放在 `SEUThesisLatexTemplate-master/defense_ppt/` 新目录下：

#### [NEW] template-inventory.md
模板 89 页的版式清单，标注每页用途和选用的版式索引。

#### [NEW] outline.md
24 页答辩 PPT 大纲：每页标题、内容要点、配图、对应模板源页索引、演讲者备注。

#### [NEW] rearrange-order.txt
记录 `rearrange.py` 使用的模板页索引序列（如 `0,1,2,24,31,...`）。

#### [NEW] replacement-text.json
按 `inventory.py` 提取的文本清单，为每个形状填充论文内容的替换 JSON。

#### [NEW] insert-images.py
图片插入脚本：将 `figures/content/` 下的 PDF 图（需先转 PNG）和 JPG 截图按位置插入对应页。

#### [NEW] build.sh
一键构建脚本，串联 rearrange→inventory→replace→图片插入→缩略图验证。

#### [NEW] 答辩讲稿.md
逐页口播词（24 页，按 15-20 分钟节奏分配时长），含开场白和结束语。

#### [NEW] 答辩问答预案.md
结合盲审意见的预测问题与回答（覆盖创新性、单seed、异常阈值、与[66]区分、系统测试等防守点）。

#### [NEW] 答辩PPT_吴子澳.pptx
最终产物：填充完成、插图完成、内嵌演讲者备注的答辩 PPT。

---

## 制作流程（pptx skill 工作流二）

### 阶段一：准备与分析
1. 创建 `defense_ppt/` 工作目录
2. 用 `thumbnail.py` 生成模板 89 页缩略图，确认各版式视觉效果
3. 将选用的 PDF 图片批量转为 PNG（`soffice` 或 `pdftoppm`，150dpi），存入 `defense_ppt/images/`
4. 编写 `template-inventory.md` 和 `outline.md`

### 阶段二：复制重排幻灯片
5. 用 `rearrange.py` 按 `rearrange-order.txt` 从模板抽取 24 页生成 `working.pptx`

### 阶段三：填充文本
6. 用 `inventory.py` 提取 `working.pptx` 全部文本形状到 `text-inventory.json`
7. 基于清单编写 `replacement-text.json`（论文内容，含 paragraphs 字段）
8. 用 `replace.py` 应用替换生成 `filled.pptx`

### 阶段四：插入图片
9. 运行 `insert-images.py`，将架构图/雷达图/可视化图/系统截图插入对应页

### 阶段五：内嵌演讲者备注
10. 用 python-pptx 将 `答辩讲稿.md` 的每页口播词写入对应幻灯片的 notes_slide

### 阶段六：验证与产出
11. 用 `thumbnail.py` 生成最终缩略图，逐页视觉检查（文字溢出/图片错位/版式问题）
12. 修正问题后输出 `答辩PPT_吴子澳.pptx`
13. 编写 `答辩问答预案.md`

---

## Verification Plan

### Automated Tests
- 每个脚本生成后立即运行，确认无报错且产出文件存在
- `python -c "from pptx import Presentation; p=Presentation('答辩PPT_吴子澳.pptx'); print(len(p.slides))"` 验证页数正确
- 生成最终缩略图网格 `thumbnail.py 答辩PPT_吴子澳.pptx`，检查每页布局

### Manual Verification
- [manual] 用户用 PowerPoint/Keynote 打开 `答辩PPT_吴子澳.pptx`，确认能正常打开、校徽配色版式正常
- [manual] 用户逐页核对文字内容与论文一致、图片清晰无变形
- [manual] 用户对照 `答辩讲稿.md` 试讲，确认 15-20 分钟时长合适
- [manual] 用户审阅 `答辩问答预案.md`，补充个性化回答

updateAtTime: 2026/5/30 23:49:27

planId: 2aff2b43-003c-4423-95cd-12ac090a3ce3