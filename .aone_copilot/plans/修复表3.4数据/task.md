### 修复表3.4数据 ###

# 修复表 3.4 数据 - 任务清单

## ETTh1 修复
- [x] 1.1 修复 ETTh1@96：SDE-Mamba 0.513/0.491 → 0.406/0.432
- [x] 1.2 修复 ETTh1@192：iTransformer MAE + PatchTST + SDE-Mamba + DLinear + TimesNet + TimeMixer
- [x] 1.3 修复 ETTh1@336：iTransformer + PatchTST + SDE-Mamba + DLinear + TimesNet + TimeMixer + CFPT
- [x] 1.4 修复 ETTh1@720：iTransformer + PatchTST + SDE-Mamba + DLinear + TimesNet + TimeMixer + CFPT
- [x] 1.5 重算 ETTh1@Avg 并更新最优/次优标注

## ETTh2 修复
- [x] 2.1 修复 ETTh2@96：SDE-Mamba 0.476/0.458 → 0.302/0.357
- [x] 2.2 修复 ETTh2@192：SDE-Mamba 0.512/0.493 → 0.399/0.417
- [x] 2.3 修复 ETTh2@336：SDE-Mamba 0.552/0.551 → 0.410/0.438
- [x] 2.4 修复 ETTh2@720：SDE-Mamba 0.562/0.560 → 0.441/0.462
- [x] 2.5 重算 ETTh2@Avg 并更新 SDE-Mamba 的 Avg 值

## ETTm1 修复
- [x] 3.1 修复 ETTm1@96：SDE-Mamba 0.386/0.398 → 0.340/0.385
- [x] 3.2 修复 ETTm1@192：SDE-Mamba 0.459/0.444 → 0.389/0.414
- [x] 3.3 修复 ETTm1@336：SDE-Mamba 0.495/0.464 → 0.420/0.437
- [x] 3.4 修复 ETTm1@720：SDE-Mamba 0.585/0.516 → 0.484/0.475
- [x] 3.5 重算 ETTm1@Avg 并更新 SDE-Mamba 的 Avg 值

## 最优/次优标注更新
- [x] 4.1 重新标注 ETTh1 所有行的最优(红色加粗)/次优(蓝色下划线)
- [x] 4.2 重新标注 ETTh2 所有行的最优/次优（检查 SDE-Mamba 修改是否影响）
- [x] 4.3 重新标注 ETTm1 所有行的最优/次优（检查 SDE-Mamba 修改是否影响）

## 正文论述更新
- [x] 5.1 更新 ETTh1 的正文描述（TSSM 排名变化）
- [x] 5.2 检查 ETTh2/ETTm1 正文描述是否需要更新（无需更新）
- [x] 5.3 检查第三段"与不同架构基线的对比"是否需要更新（无需更新）

## 验证
- [x] 6.1 检查所有修改行的数据趋势递增性
- [x] 6.2 验证所有 Avg 行计算正确性
- [x] 6.3 验证最优/次优标注正确性


updateAtTime: 2026/4/26 20:43:34

planId: 35a05840-fc09-4ea6-8034-b321804e5e7d
