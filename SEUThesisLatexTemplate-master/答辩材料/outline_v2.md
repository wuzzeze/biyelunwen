# 答辩 PPT v2 内容→新模板版式映射

新模板：`东南大学止于至善学术风 PPT 模板_v1.5-cn (1).pptx`（67页，16:9，版式丰富）
输出：`答辩PPT_v2.pptx`，约 24 页，15-20min。数据以论文 `chapters/*.tex` 为准。

策略：借新模板更丰富版式重新优化编排——动机/挑战用并列/流程版式，架构用图文搭配，实验用图表展示，系统用样机展示。保留模板 GROUP 图形样式只换文字。

## 页面映射表（v2 最终页序 → 新模板源页索引）

| v2页 | 内容 | 源页idx | 版式类型 | 复用图片 |
|------|------|---------|---------|---------|
| 1 | 封面 | 0 | 封面 | — |
| 2 | 目录（6章节） | 1 | 目录6项 | — |
| 3 | 分隔：研究背景与意义 | 3 | 章节分隔1 | — |
| 4 | 研究背景：两大任务+应用 | 16 | 两对比页 | bg_mts / bg_two_tasks |
| 5 | 研究现状与四大挑战 | 20 | 四并列页 | — |
| 6 | 研究内容：三大贡献 | 17 | 三并列页 | — |
| 7 | 分隔：TSSM 预测方法 | 4 | 章节分隔2 | — |
| 8 | TSSM 研究动机（三痛点+Mamba） | 17 | 三并列页 | — |
| 9 | TSSM 整体架构（双分支） | 14 | 图文搭配 | tssm_framework |
| 10 | TDE 时间分解编码器 | 14 | 图文搭配 | tde_architecture |
| 11 | SSE 频谱相似度编码器 | 14 | 图文搭配 | sse_architecture |
| 12 | TSSM 主实验（雷达） | 27 | 图表展示 | tssm_radar |
| 13 | TSSM 消融+效率+回看 | 14 | 图文搭配 | lookback_analysis |
| 14 | 分隔：FSSM-AD 异常检测 | 5 | 章节分隔3 | — |
| 15 | FSSM-AD 研究动机（两价值） | 16 | 两对比页 | freq_patching_vis |
| 16 | FSSM-AD 整体架构（单通路） | 14 | 图文搭配 | fssm_ad_architecture |
| 17 | 核心机制（CFM+GST+双域评分） | 16 | 两对比页 | dual_score_vis |
| 18 | FSSM-AD 主实验（雷达） | 27 | 图表展示 | fssm_ad_radar |
| 19 | FSSM-AD 消融+可视化 | 14 | 图文搭配 | anomaly_detection_vis |
| 20 | 分隔：系统设计与实现 | 6 | 章节分隔4 | — |
| 21 | 系统架构+八大模块 | 14 | 图文搭配 | system_architecture |
| 22 | 系统界面截图（4图） | 38 | 多端样机 | 5_dashboard/train_monitor/predict/anomaly |
| 23 | 总结与展望（三贡献） | 17 | 三并列页 | — |
| 24 | 致谢 | 58 | 致谢页 | — |

## rearrange 索引序列（0-based）

```
0,1,3,16,20,17,4,17,14,14,14,27,14,5,16,14,16,27,14,6,14,38,17,58
```

共 24 页。说明：源页 14(图文搭配) 复用 7 次（架构图页）、16(两对比) 复用 3 次、17(三并列) 复用 3 次。rearrange.py 支持重复索引。

## 各页填充落点（shape 路径，含 GROUP）

| v2页 | 源版式 | 填充落点 |
|------|--------|---------|
| 1封面 | 0 | txt0标题/txt1日期/grp2>txt1答辩人/grp3>txt1导师 |
| 2目录 | 1 | grp0/3/1/4/2/5>txt0 六章节名（序号01-06） |
| 3-7-14-20分隔 | 3/4/5/6 | txt0 章节标题 |
| 4研究背景 | 16两对比 | s8/s5左(时间序列预测)、s10/s6右(异常检测) + 2概念图 |
| 5四挑战 | 20四并列 | 4组标题+内容(group内s4/s6/s5+顶层s7/s11)+s16说明 |
| 6/8/23三并列 | 17 | s4/s3、s7/s6、s10/s9 三组标题+内容 |
| 9-13架构 | 14图文 | s2标题/s3正文/s4[PIC]架构图 |
| 12/18实验 | 27图表 | s5/s7/s4文本 + 雷达图替换图表区 |
| 15/17两对比 | 16 | 左右各标题+正文 + 图 |
| 22系统截图 | 38多端样机 | 4组PIC位插4张系统截图 |
| 24致谢 | 58 | txt5致谢正文 |

## 复用图片（figures_png/ 已转PNG，避开_old/_en）

tssm_framework, tde_architecture, sse_architecture, tssm_radar, lookback_analysis,
fssm_ad_architecture, freq_patching_vis, dual_score_vis, fssm_ad_radar,
anomaly_detection_vis, system_architecture, 5_dashboard/train_monitor/predict/anomaly
+ figures/ 概念图 bg_mts, bg_two_tasks

## 时间分配（scientific-slides 原则）

- 引言(页3-6)≈3.5min | TSSM(页7-13)≈7min | FSSM-AD(页14-19)≈6min
- 系统(页20-22)≈2.5min | 总结+致谢(页23-24)≈1.3min
- Results 主导：两模型合计 ≈13min（68%）
