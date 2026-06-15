### 盲审意见修复 ###
# 盲审意见修复任务清单

## P3：统一 Gumbel-Softmax 术语
- [x] 修改 chapter2.tex 第 247 行：删除"实际实现中采用 Softmax 软采样方式"的表述，改为直接使用 Gumbel-Softmax
- [x] 全文搜索确认不再有其他与 Gumbel-Softmax 不一致的表述

## P5：删除效率数据引用标注 + 统一实验环境
- [x] 修改 chapter3.tex 第 531 行：删除"引用自 SDE 论文"标注，A100 改为 Tesla V100 32G
- [x] 修改 chapter4.tex 第 432 行：A100 改为 Tesla V100 32G
- [x] 全文搜索确认不再有 A100、MAC 等关键词

## P9：精简偏长的 caption
- [x] 精简 chapter3.tex 中 5 个偏长的 caption（行 321、388、500、514、571）
- [x] 精简 chapter4.tex 中 3 个偏长的 caption（行 306、475、486）

## 验证
- [x] 编译论文确认所有修改效果

updateAtTime: 2026/4/25 18:25:40

planId: c749df10-788a-4098-acbd-ee7e5297f0a8