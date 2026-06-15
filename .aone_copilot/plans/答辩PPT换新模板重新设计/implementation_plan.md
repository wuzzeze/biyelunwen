### 答辩PPT换新模板重新设计 ###
将已成型的24页硕士答辩内容（文本/图片/讲稿/备注）迁移并重新优化编排到新换的东南大学"止于至善学术风"67页模板，借助新模板更丰富的版式（并列/流程/对比/图文/图表/样机），保留模板GROUP图形样式仅替换文字，输出答辩PPT_v2.pptx。

# 答辩PPT换新模板重新设计

## 背景

用户更换了一套新的东南大学官方模板（`东南大学止于至善学术风 PPT 模板_v1.5-cn (1).pptx`，67页，16:9，19个版式），希望把已经做好的24页答辩内容迁移过去，并借新模板更丰富的版式重新优化页面编排。

现有内容资产**全部齐全且可直接复用**：
- 24页文本内容（`replacement-text.json`）
- 16张论文图PNG（`figures_png/`）+ 2张概念图（`figures/bg_*.png`）
- 答辩讲稿（`答辩讲稿.md`）、答辩问答（`答辩问答.md`）

本质工作 = **页面重排 + 文字填充 + 图片插入**，内容数据不变（一切以论文 `chapters/*.tex` 为准），输出新文件保留旧文件。

## Proposed Changes

新模板已通过两路 sub agent 完成深度解析，所有目标版式页的文本框路径/坐标/字号/图片占位区已精确掌握，映射方案见 [outline_v2.md](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/答辩材料/outline_v2.md)。

---

### 阶段一：页面重排（生成骨架）

按 outline_v2 的索引序列从新模板抽取/复用版式页，生成24页骨架。

索引序列（0-based）：`0,1,3,16,20,17,4,17,14,14,14,27,14,5,16,14,16,27,14,6,14,38,17,58`

#### [NEW] working_v2.pptx
用 `rearrange.py` 按索引序列复制重排，生成24页骨架（含模板原始GROUP图形样式）。

---

### 阶段二：文本填充（保留GROUP样式换文字）

由于新模板大量文本嵌在GROUP内（多层嵌套），`replace.py` 的纯文本匹配可能无法精准定位。改用**python-pptx递归遍历GROUP按shape路径定位**的专用填充脚本。

#### [NEW] fill_text_v2.py
- 递归遍历每页shape（含GROUP嵌套），按 outline_v2 落点表精确定位文本框
- 写入文字时**显式保留原run字号/字体**（解决 `?pt` 继承问题）
- 覆盖：封面/目录6项/6个分隔页/各内容页
- 重点处理 GROUP 内填充：页1目录(grp0-5)、页20四并列(部分group)、页24六并列(全group)、页58致谢(双层嵌套)

文本内容映射（24页→新版式，节选）：
- **封面**：标题《面向多变量时间序列的预测与预测驱动异常检测方法研究》/答辩人/导师/日期
- **目录6项**：①研究背景 ②TSSM预测模型 ③FSSM-AD异常检测 ④系统设计 ⑤总结展望 ⑥（合并或留参考文献）
- **四大挑战**（页5，四并列版式）：维度纠缠/非平稳耦合/跨变量粗粒度/频域利用不足
- **三大贡献**（页6/23，三并列）：TSSM/FSSM-AD/原型系统
- **架构页**（图文搭配）：标题+核心机制说明+架构图

> [!NOTE]
> 模型命名严格沿用论文：TSSM=时频状态空间模型，FSSM-AD=频域感知状态空间异常检测模型。关键数据（TSSM 3.87M参数、Weather MSE 0.227；FSSM-AD 2.83M参数、20点16项SOTA）以讲稿/论文为准。

---

### 阶段三：图片插入（按新版式重新定位）

复用 `figures_png/` 和 `figures/` 已转好的PNG，按新模板各版式的图片占位区精确插入。

#### [NEW] insert_figures_v2.py
- 架构图→图文搭配页 `s4[PIC]` 区（约4.88×3.38英寸），保持宽高比
- 雷达图→图表展示页中部空白区
- 系统截图4张→多端样机页 `grp1[PIC]` 内嵌位
- 概念图 bg_mts/bg_two_tasks→研究背景页两对比区
- 图片清单（共16张）：tssm_framework, tde_architecture, sse_architecture, tssm_radar, lookback_analysis, fssm_ad_architecture, freq_patching_vis, dual_score_vis, fssm_ad_radar, anomaly_detection_vis, system_architecture, 4张系统截图, 2张概念图

---

### 阶段四：演讲者备注 + 验证

#### [MODIFY] add_notes.py
复用现有 `add_notes.py` 逻辑，将讲稿口播逐字稿写入 v2 各页备注（页序对应调整）。

#### [NEW] 答辩PPT_v2.pptx
最终交付文件。生成后做自动审计：检查无模板无关残留图、无文字溢出、图片位置合理。

> [!IMPORTANT]
> 讲稿 `答辩讲稿.md` 和问答 `答辩问答.md` 内容不变（页序一致），无需重写。

## Verification Plan

### Automated Tests
- 用 python-pptx 审计脚本检查：24页齐全、各页shape无空文本框残留占位文字、图片均在画布内不重叠、无模板示例图残留
- 逐页打印文本框内容核对是否填充正确

### Manual Verification
- [manual] 用户在 PowerPoint/WPS 打开 `答辩PPT_v2.pptx` 验证版式/配色/文字/图片正常、GROUP图形样式完整
- [manual] 用户按讲稿试讲验证时长15-20分钟
- [manual] 用户核对数据与论文一致

updateAtTime: 2026/5/31 16:52:22

planId: 72ad67cb-d68e-489d-b1e3-fb81ddc48542