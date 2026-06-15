# 答辩 PPT 内容大纲与模板页映射

论文：《面向多变量时间序列的预测与预测驱动异常检测方法研究》
目标：约 23 页，15-20 分钟。数据一切以论文 `chapters/*.tex` 为准。

## 页面映射表（最终页序 → 模板源页索引）

| 最终页 | 内容 | 模板源页 | 复用图片(figures/content/) | 时长 |
|--------|------|---------|---------------------------|------|
| 1 | 封面 | 0 | — | 0.5min |
| 2 | 目录 | 1 | — | 0.3min |
| 3 | 分隔：研究背景与意义 | 2 | — | — |
| 4 | 研究背景：应用场景+数据爆发 | 25 | — | 1min |
| 5 | 研究现状与四大挑战 | 31 | — | 1.5min |
| 6 | 研究内容：四问题↔三贡献 | 24 | — | 1min |
| 7 | 分隔：TSSM 预测方法 | 14 | — | — |
| 8 | TSSM 研究动机（三痛点） | 24 | — | 1min |
| 9 | TSSM 整体架构（双分支） | 26 | tssm_framework.pdf | 1.5min |
| 10 | TDE 时间分解编码器 | 25 | tde_architecture.pdf | 1min |
| 11 | SSE 频谱相似度编码器 | 25 | sse_architecture.pdf | 1.5min |
| 12 | TSSM 主实验结果（雷达） | 36 | tssm_radar.pdf | 1.5min |
| 13 | TSSM 消融+效率+回看 | 37 | lookback_analysis.pdf | 1.5min |
| 14 | 分隔：FSSM-AD 异常检测 | 30 | — | — |
| 15 | FSSM-AD 研究动机 | 25 | freq_patching_vis.pdf | 1min |
| 16 | FSSM-AD 整体架构（五机制） | 26 | fssm_ad_architecture.pdf | 1.5min |
| 17 | 核心机制：CFM+GST+双域评分 | 25 | dual_score_vis.pdf | 1.5min |
| 18 | FSSM-AD 主实验结果 | 36 | fssm_ad_radar.pdf | 1.5min |
| 19 | FSSM-AD 消融+效率+可视化 | 37 | anomaly_detection_vis.pdf | 1min |
| 20 | 分隔：系统设计与实现 | 35 | — | — |
| 21 | 系统架构+功能展示 | 26 | system_architecture.pdf | 1.5min |
| 22 | 系统界面截图展示 | 24 | 5_dashboard/5_train_monitor/5_predict/5_anomaly.jpg | 1min |
| 23 | 总结与展望 | 31 | — | 1min |
| 24 | 致谢页 | 48 | — | 0.3min |

## rearrange 索引序列（0-based，给 rearrange.py）

```
0,1,2,25,31,24,14,24,26,25,25,36,37,30,25,26,25,36,37,35,26,24,31,48
```

共 24 页。说明：同一模板页（如 24/25/26/36/37）被多次复用，rearrange.py 支持重复索引复制该页。

## 复用图片清单（最终用到的，全部确认存在，避开 _old/_en）

| 图片 | 类型 | 用于页 |
|------|------|--------|
| tssm_framework.pdf | 架构图 | 9 |
| tde_architecture.pdf | 架构图 | 10 |
| sse_architecture.pdf | 架构图 | 11 |
| tssm_radar.pdf | 雷达图 | 12 |
| lookback_analysis.pdf | 折线分析 | 13 |
| fssm_ad_architecture.pdf | 架构图 | 16 |
| freq_patching_vis.pdf | 频域分片对比 | 15 |
| dual_score_vis.pdf | 双域评分曲线 | 17 |
| fssm_ad_radar.pdf | 雷达图 | 18 |
| anomaly_detection_vis.pdf | 异常可视化 | 19 |
| system_architecture.pdf | 系统架构 | 21 |
| 5_dashboard.jpg 等4张 | 系统截图 | 22 |

## 内容侧重（scientific-slides 时间分配）

- 引言（页 3-6）：约 3.5min（≈18%）
- TSSM（页 7-13）：约 7min
- FSSM-AD（页 14-19）：约 6min
- 两模型合计 ≈ 13min（≈68%，符合 Results 主导原则）
- 系统（页 20-22）：约 2.5min
- 总结+致谢（页 23-24）：约 1.3min
