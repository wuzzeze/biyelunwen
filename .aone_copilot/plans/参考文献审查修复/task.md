### 参考文献审查修复 ###

# 参考文献审查修复任务清单

## 1. 更新已正式发表的 arXiv Preprint

- [x] 1.1 更新 gu2023mamba → COLM 2024
- [x] 1.2 更新 kingma2015adam → ICLR 2015
- [x] 1.3 更新 xu2024fits → ICLR 2024
- [x] 1.4 更新 qiu2024tfb → PVLDB 2024
- [x] 1.5 更新 cho2014gru → EMNLP 2014
- [x] 1.6 更新 ahamed2024timemachine → ECAI 2024
- [x] 1.7 更新 han2024mcformer → IEEE IoT Journal
- [x] 1.8 更新 zhao2024rethinking → ICLR 2024
- [x] 1.9 更新 yi2023survey → NeurIPS 2023 (FreTS)
- [x] 1.10 更新 das2024decoder → ICML 2024
- [x] 1.11 更新 wang2024smamba → Neurocomputing 2025
- [x] 1.12 更新 liu2024kan → ICLR 2025
- [x] 1.13 更新 nie2024channel → CIKM 2024
- [x] 1.14 搜索确认并更新 xu2024fourierkan、ansari2024chronos、liu2024taming

## 2. 修正 @article/@inproceedings 类型错误

- [x] 2.1 修正 hundman2018detecting、gu2020hippo、gupta2022diagonal → @inproceedings
- [x] 2.2 修正 dao2024mamba2、smith2023s5、hasani2023liquid → @inproceedings
- [x] 2.3 修正 dong2024timesiam、liu2024timer、jin2024timellm → @inproceedings
- [x] 2.4 修正 chen2024pathformer、woo2024unified、zhang2024crossgnn → @inproceedings
- [x] 2.5 修正 wang2024card、cao2024tempo、ekambaram2024ttms → @inproceedings
- [x] 2.6 修正 ilbert2024samformer、gao2024units、goswami2024moment → @inproceedings
- [x] 2.7 修正 ulyanov2016instance: @inproceedings → @article

## 3. 统一 booktitle 格式

- [x] 3.1 统一 KDD 系列 booktitle 格式
- [x] 3.2 统一 ICML 系列（修复 skolr2025）
- [x] 3.3 统一 IJCAI 系列（修复 freeformer2025）

## 4. 去除重复条目

- [x] 4.1 删除 chen2024duet（保留 cheng2025duet）
- [x] 4.2 删除 liang2024moderntcn（保留 liu2024moderntcn）
- [x] 4.3 修复 tex 文件中对删除条目的引用

## 5. 补充中文文献

- [x] 5.1 添加 9 篇中文文献到 reference.bib
- [x] 5.2 在第一章/第二章正文中合适位置引用中文文献

## 6. 编译验证

- [x] 6.1 执行 xelatex + bibtex 三遍编译
- [x] 6.2 检查 undefined citation 警告（结果：无任何 undefined citation）
- [x] 6.3 检查参考文献列表渲染效果（编译成功，108页）

- [ ] 6.1 执行 xelatex + bibtex 三遍编译
- [ ] 6.2 检查 undefined citation 警告
- [ ] 6.3 检查参考文献列表渲染效果


updateAtTime: 2026/4/24 11:33:01

planId: ec7208ff-81c3-4fcb-903e-5edcabc02361