
# 第四章图表绘制与热力图恢复 — 任务清单

## Plan 1: 绘制第四章缺失的模型结构图

- [x] 1.1 使用 drawio-skill 绘制 FSSM-AD 整体架构图（fssm_ad_architecture.drawio）
  - [x] 1.1.1 设计上下分层布局，包含所有模块和维度标注
  - [x] 1.1.2 生成 .drawio 文件到 figures/content/ 目录
- [x] 1.2 使用 drawio-skill 绘制频域分片与 Fourier-KAN 投影模块结构图（freq_patching_module.drawio）
  - [x] 1.2.1 设计左右流向布局，展示 FFT→分片→投影的完整流程
  - [x] 1.2.2 生成 .drawio 文件到 figures/content/ 目录
- [x] 1.3 修改 chapter4.tex，将 2 个 fbox 占位替换为 includegraphics 引用
  - [x] 1.3.1 替换 fig:fssm_ad_architecture 的 fbox 为 includegraphics
  - [x] 1.3.2 替换 fig:freq_patching 的 fbox 为 includegraphics

## Plan 2: 热力图查找

- [x] 2.1 搜索所有 .tex 文件中的热力图相关内容（已完成，未找到）

## Plan 3: 异常检测领域调研报告（本次不执行，后续单独计划）

- [ ] 3.1 （后续计划）撰写异常检测领域调研报告

## 收尾工作

- [x] 4.1 更新 AGENT.md 变更日志


---
生成时间: 2026/4/17 15:26:29
planId: 