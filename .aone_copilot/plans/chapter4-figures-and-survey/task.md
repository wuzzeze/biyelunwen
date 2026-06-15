### chapter4-figures-and-survey ###

# 任务清单

## 子计划 A：第四章结构图绘制（5 个）

- [ ] A1. 重绘 FSSM-AD 整体架构图 → fssm_ad_architecture.drawio（改进布局、层次、标注）
- [ ] A2. 重绘频域分片与 Fourier-KAN 投影模块图 → freq_patching_module.drawio（改进直观性）
- [ ] A3. 新增 CFM（能量感知通道融合）模块结构图 → cfm_module.drawio
- [ ] A4. 新增 GST（门控锐化温度）模块结构图 → gst_module.drawio
- [ ] A5. 新增双域异常评分机制结构图 → dual_score_module.drawio
- [ ] A6. 检查 drawio CLI 可用性，批量导出 5 个 drawio 为 PDF
- [ ] A7. 修改 chapter4.tex，在 CFM 小节插入 cfm_module 结构图 figure 环境
- [ ] A8. 修改 chapter4.tex，在 GST 小节插入 gst_module 结构图 figure 环境
- [ ] A9. 修改 chapter4.tex，在双域评分小节插入 dual_score_module 结构图 figure 环境
- [ ] A10. 编译大论文验证图表显示正确

## 子计划 B：已有 drawio 转 PDF

- [ ] B1. 将 fssm_ad_dataflow.drawio 导出为 PDF

## 子计划 C：热力图定位与复制

- [ ] C1. 将 vis_output/spectral_heatmap/ 下的热力图 PDF 复制到 figures/content/
- [ ] C2. 告知用户热力图位置，确认是否在 chapter3 中启用

## 子计划 D：异常检测调研文档扩充

- [ ] D1. 新增"存在的问题与挑战"章节到 anomaly_detection_survey.tex
- [ ] D2. 新增"FSSM-AD 模型详解"章节（设计理念、解决的问题、模型结构、训练推理流程）
- [ ] D3. 用 drawio-skill 绘制四大范式对比示意图 → paradigm_comparison.drawio
- [ ] D4. 用 drawio-skill 绘制 TSSM 与 FSSM-AD 架构对比图 → tssm_vs_fssm_ad.drawio
- [ ] D5. 将调研文档新增的 drawio 导出为 PDF
- [ ] D6. 在调研文档中引用新绘制的图表
- [ ] D7. 独立编译调研文档验证无错误

## 收尾

- [ ] E1. 更新 AGENT.md 变更日志


updateAtTime: 2026/4/17 16:52:15

planId: fc77555c-61fc-4575-a2da-6597ac08109e