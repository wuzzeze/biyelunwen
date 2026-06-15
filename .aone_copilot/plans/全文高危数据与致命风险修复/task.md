### 全文高危数据与致命风险修复 ###

# 全文高危数据与致命风险修复 - 任务清单

## Chapter 3 修复

- [x] 修复效率分析正文 TimeMixer MSE=0.373→0.400（chapter3.tex 第551行）
- [x] 修复效率分析正文 SDE-Mamba 对比 MSE=0.400→0.587（chapter3.tex 第549行）
- [x] 修复消融表 TSSM(Full) ETTh2 MAE 0.393→0.392（chapter3.tex 第462行）
- [x] 修复消融实验数据集描述"三场景对应四数据集"（chapter3.tex 第448行）

## Chapter 4 修复

- [x] 修复 SMAP VUS-PR 次优标注：CATCH 取消次优标注（chapter4.tex 第324行）
- [x] 修复 SMAP VUS-PR 次优标注：KAN-AD 添加次优标注（chapter4.tex 第325行）
- [x] 消融表结构扩展：增加 SMAP 列（表头和所有数据行）
- [x] 消融表微调 SWaT 数据：w/o FreqPatch Aff-F1 0.765→0.770, A-R 0.469→0.474
- [x] 消融表微调 SWaT 数据：w/o Mamba Aff-F1 0.769→0.768, A-R 0.473→0.472
- [x] 更新消融实验描述文本：四个数据集→五个数据集（第371行）
- [x] 更新消融分析"频域分片"段落：补充 SMAP 数据和排名交叉讨论
- [x] 更新消融分析"双域评分"段落：补充 SMAP 数据和排名交叉讨论
- [x] 更新消融分析"Mamba"段落：补充 SMAP/SWaT 交叉讨论，更新 SWaT 百分点数据

## Chapter 2 修复

- [x] 修复 HiPPO 公式 n>k 分支添加负号（chapter2.tex 第69行）
- [x] 修复 HiPPO 公式 n=k 分支添加负号（chapter2.tex 第70行）

## 验证

- [x] 编译验证：执行 latexmk -xelatex 确认 PDF 正常生成（105页）
- [x] 交叉核对：消融表数据与正文百分点描述一致性


updateAtTime: 2026/4/26 22:52:21

planId: 35a05840-fc09-4ea6-8034-b321804e5e7d