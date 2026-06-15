### 替换论文基线模型 ###

# 替换论文基线模型 - 任务清单

## 第三章（TSSM 预测）

### 基线列表与描述
- [x] 将第三章基线模型列表从 itemize 格式改为三线表格式
- [x] 替换基线模型描述：删除 FITS/Crossformer/Stationary，添加 SKOLR/FreEformer/CFPT

### 主实验结果表格
- [x] 更新 `tab:tssm_main_results` 表头：Crossformer→FreEformer, Stationary→SKOLR, FITS→CFPT
- [x] 将新模型的数据列用 `--` 占位（待用户截图后填入）
- [x] 暂时移除所有最优/次优标注（待数据填入后重新标注）

### 实验分析文字
- [x] 更新第三章主实验分析段落（约第370-400行），将旧模型名称替换为新模型
- [x] 更新可视化对比图部分：将 FITS 替换为 CFPT（subfloat 标签和引用）
- [x] 更新消融实验分析中涉及旧模型名称的文字

## 第四章（FSSM-AD 异常检测）

### 基线列表
- [x] 更新 `tab:fssm_ad_baselines` 三线表：删除 Anomaly Transformer/TimesNet/D3R，添加 KAN-AD/Pi-Transformer/OracleAD

### 主实验结果表格
- [x] 更新 `tab:fssm_ad_main_results` 表头和数据行：替换对应模型
- [x] 将新模型的数据列用 `--` 占位（待用户截图后填入）
- [x] 暂时移除所有最优/次优标注（待数据填入后重新标注）

### 实验分析文字
- [x] 更新第四章主实验分析段落，将旧模型名称替换为新模型

## 参考文献
- [x] 在 bib 文件中添加 SKOLR/FreEformer/CFPT/KAN-AD/Pi-Transformer/OracleAD 的 BibTeX 条目
- [x] 检查并清理不再引用的旧参考文献条目（确认旧条目在 chapter1/chapter2 文献综述中仍被引用，无需删除）

## 数据填入（用户截图后执行）
- [ ] 根据用户截图填入第三章 SKOLR 的分预测长度数据
- [ ] 根据用户截图填入第三章 FreEformer 的分预测长度数据
- [ ] 根据用户截图填入第三章 CFPT 的分预测长度数据
- [ ] 根据用户截图填入第四章 KAN-AD 的 P/R/F1 数据
- [ ] 根据用户截图填入第四章 Pi-Transformer 的 P/R/F1 数据
- [ ] 根据用户截图填入第四章 OracleAD 的 P/R/F1 数据
- [ ] 重新标注所有表格的最优（红色加粗）和次优（蓝色下划线）
- [ ] 更新实验分析文字中的具体数值引用


updateAtTime: 2026/4/21 20:40:21

planId: 