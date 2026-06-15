### chapter4-adansmamba-thesis ###

# 第四章（AdaNSMamba）写作准备任务清单

## 阶段一：实验数据收集（可与阶段二并行）

- [ ] 运行 ETTh2 数据集训练：`bash scripts/AdaNSMamba/ETTh2.sh`
- [ ] 运行 ETTh1 数据集训练：`bash scripts/AdaNSMamba/ETTh1.sh`
- [ ] 运行 ETTm2 数据集训练：`bash scripts/AdaNSMamba/ETTm2.sh`
- [ ] （可选）运行 Weather 数据集训练：`bash scripts/AdaNSMamba/weather.sh`
- [ ] 汇总所有数据集的实验结果到统一表格

## 阶段二：论文调研与资料准备

- [x] 精读 FredNormer 论文（papers/FredNormer.pdf），提取 Algorithm 1/2 和实验结果
- [ ] 精读 ChannelNormalization 论文（papers/ChannelNormalization.pdf），提取 CN/ACN 方法和实验结果
- [x] 通过 tbstars-scholar-paper-search 搜索非平稳性相关论文，收集 ETT 数据集上的基线结果
- [ ] 精读 papers 目录中的 FreDN、CFPT 等频域相关论文，筛选可用基线结果
- [ ] 阅读 2-3 篇参考毕业论文的第四章，总结写作模式和行文逻辑
- [ ] 整理可用的对比基线方法列表和对应的实验数据

## 阶段三：LaTeX 准备

- [ ] 补充 reference.bib：添加 FredNormer、ChannelNormalization、RevIN、Non-stationary Transformers 等引用
- [ ] 准备 AdaNSMamba 架构图（整体数据流图）
- [ ] 准备 FrequencyStabilityNorm 模块示意图
- [ ] 准备 ChannelAdaptiveAffine 模块示意图
- [ ] 准备实验结果对比表格（三线表格式）

## 阶段四：第四章写作

- [ ] 编写 4.1 研究动机：从 TSSM 的局限引出非平稳性问题，提出 AdaNSMamba
- [ ] 编写 4.2 AdaNSMamba 模型
  - [ ] 4.2.1 模型整体框架：架构图 + 数据流描述
  - [ ] 4.2.2 频域自适应归一化模块（FrequencyStabilityNorm）
  - [ ] 4.2.3 通道自适应仿射变换模块（ChannelAdaptiveAffine）
  - [ ] 4.2.4 序列建模骨干与预测头
- [ ] 编写 4.3 实验与分析
  - [ ] 4.3.1 数据集和评价指标
  - [ ] 4.3.2 对比实验（主实验表格 + 分析）
  - [ ] 4.3.3 消融实验（FreqNorm/ChannelNorm 各组件的贡献）
  - [ ] 4.3.4 可视化分析（预测曲线 + 频谱分析）
- [ ] 编写 4.4 本章小结

## 阶段五：更新上下文文档

- [ ] 更新 .copilot_context/TSSM_THESIS_CONTEXT.md，补充 AdaNSMamba 相关信息


updateAtTime: 2026/3/25 11:49:24

planId: 7cef958c-ba0d-4310-a4fe-80a2cf28fbb2