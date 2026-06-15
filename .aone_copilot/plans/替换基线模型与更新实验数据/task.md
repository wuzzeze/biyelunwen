### 替换基线模型与更新实验数据 ###

# 替换基线模型与更新实验数据 - 任务清单

## 第一阶段：论文下载与数据提取

- [ ] 1.1 下载 FreEformer 论文 PDF (arxiv 2501.13989) 并提取 Weather/ETTh1/ETTh2/ETTm1/ETTm2/ECL/Traffic 数据集上的 MSE/MAE 数据
- [ ] 1.2 搜索并下载 CFPT 论文，提取相同数据集上的实验数据
- [ ] 1.3 下载 KAN-AD 论文 PDF (arxiv 2411.00278) 并提取 PSM/MSL/SMAP/SMD/SWaT 上的 Precision/Recall/F1 数据
- [ ] 1.4 搜索并下载 OracleAD 论文 (arxiv 2510.16511)，提取异常检测实验数据
- [ ] 1.5 搜索并下载 PhysDiff 论文，提取异常检测实验数据
- [ ] 1.6 将所有提取的数据整理到临时文件 /tmp/baseline_data.md 中

## 第二阶段：修改第三章

- [ ] 2.1 将第三章基线方法列表从 itemize 改为三线表，替换模型条目（FITS/Crossformer/Stationary → SKOLR/FreEformer/CFPT）
- [ ] 2.2 更新第三章主实验结果表 tab:tssm_main_results 的列头和数据
- [ ] 2.3 重新标注第三章主实验表中所有最优（红色加粗）和次优（蓝色下划线）
- [ ] 2.4 更新第三章实验分析文字，替换涉及旧模型的讨论
- [ ] 2.5 更新第三章可视化图片引用（将 FITS 替换为新模型）

## 第三阶段：修改第四章

- [ ] 3.1 更新第四章基线方法列表/表格，替换模型条目（Anomaly Transformer/D3R/MEMTO → KAN-AD/OracleAD/PhysDiff）
- [ ] 3.2 更新第四章主实验结果表 tab:fssm_ad_main_results 的列头和数据
- [ ] 3.3 重新标注第四章主实验表中所有最优和次优
- [ ] 3.4 更新第四章实验分析文字

## 第四阶段：参考文献与验证

- [ ] 4.1 在 references.bib 中添加 SKOLR/FreEformer/CFPT/KAN-AD/OracleAD/PhysDiff 的 BibTeX 条目
- [ ] 4.2 编译 LaTeX 验证无错误
- [ ] 4.3 更新 AGENT.md 变更日志


updateAtTime: 2026/4/21 20:19:24

planId: 