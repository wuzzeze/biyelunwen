### 参考文献全面审查 ###
# 参考文献全面审查 - 任务清单

## 批次 1：Chapter 1 独有文献验证（38 篇）
- [x] 1.1 提取 chapter1 独有文献列表
- [x] 1.2 验证这些文献的真实性和信息准确性
- [x] 1.3 检查正文引用位置和描述的正确性
- [x] 1.4 修复发现的问题
  - 修复 han2024mcformer: volume=11→11, number=14→17, pages=24659-24672→28320-28329
  - 修复 liu2021spatiotemporal_survey: 作者陈洪雷→陈洪丽
  - 修复 su2019omnianomaly: 标题改为正确的 KDD 官方标题
  - 修复 sellam2025maat: 补充关联差异建模描述
  - 修复 luo2025hybrid: 从 SSM 段落移至基于重构段落
  - 修复 ren2024ts_classification_survey: 从预测段落移除（分类综述不应引在预测段落），替换为 wang2024deep，并从 bib 删除该条目
  - 当前 bib 条目数：116

## 批次 2：Chapter 2 独有文献验证（37 篇）
- [x] 2.1 提取 chapter2 独有文献列表
- [x] 2.2 验证这些文献的真实性和信息准确性
- [x] 2.3 检查正文引用位置和描述的正确性
- [x] 2.4 修复发现的问题
  - 修复 xu2024fourierkan: 标题更正为 arXiv 原始标题，类型改为 article
  - 修复 zhang2024crossgnn: 第一作者 Zhang→Huang，年份 2024→2023，补全正确作者列表
  - 修复 wang2024smamba: 4 位作者全部替换为正确作者（8人）
  - 修复 liu2024frednormer: 6 位作者全部替换为正确作者（Piao 等 5 人）
  - 修复 liu2025channel: 标题和作者全部更正（Lee 等 3 人）
  - 修复 nie2024channel: 作者错配修正为正确的 5 人
  - 修复 das2024decoder: 作者从 5 人修正为 4 人（Das, Kong, Sen, Zhou）
  - 修复 ekambaram2024ttms: 标题更新为 NeurIPS 正式版
  - 修复 gao2024units: 标题和 venue 修正（ICML→NeurIPS）
  - 修复 qiu2024tfb: 补全完整作者列表（11人）
  - 修复 woo2022etsformer: 年份 2022→2023
  - 当前 bib 条目数：116

## 批次 3：Chapter 1 & 2 共有文献 + 跨章文献验证（35 篇）
- [x] 3.1 提取 ch1&ch2 共有文献列表（17篇）+ 跨章文献（18篇）
- [x] 3.2 验证这些文献的真实性和信息准确性
- [x] 3.3 修复发现的问题
  - 修复 yi2024frequency: 年份 2024→2023（NeurIPS 2023）
  - 修复 cheng2025duet: 第一作者 Cheng→Qiu, 补全 6 位作者
  - 修复 sde2025: 第一作者 Zhang→Weng
  - 修复 hu2025tab: 标题加 TAB 前缀, 第一作者 Hu→Qiu, pages 2788→2789, number 11→9, 补全 11 位作者
  - 修复 liu2024moderntcn: 作者 Liu,Donghao→Luo,Donghao; Luo,Xue→Wang,Xue
  - 修复 wang2024fkm: 标题更正, 作者 Wang,Yifan→Wang,Xiancheng, arXiv ID 修正, year 2024→2025
  - 修复 chang2024llmts: arXiv→ACM TIST 2025, 补全 volume/number/pages

## 批次 4：Chapter 3 & 4 独有文献验证（7 篇）
- [x] 4.1 提取 chapter3 和 chapter4 独有文献列表
- [x] 4.2 验证这些文献的真实性和信息准确性
- [x] 4.3 修复发现的问题
  - 修复 freeformer2025: 作者 Zhang,Yifan→Yue,Wenzhen, 补全 6 位作者
  - 修复 kanad2025: 作者全部替换为正确的 9 位（Zhou,Quan 等）
  - 修复 liu2024sde: 标题补全 Dependency, 作者 Liu,Yong→Weng,Zixuan, arXiv→KDD 2025
  - 修复 skolr2025: 标题修正 Linear RNN, 作者 Li,Ziyue→Zhang,Yitian, 补全 5 位作者
  - 修复 wu2021current: 年份 2021→2023（TKDE vol.35 正式发表年份）

## 批次 5：已知格式问题修复
- [x] 5.1 检查 arXiv preprint 是否已正式发表，更新 venue/volume/pages
  - chang2024llmts: arXiv→ACM TIST 2025 (vol.16, no.3)
  - liu2024sde: arXiv→KDD 2025
  - 其余 arXiv preprint 确认仍为预印本
- [x] 5.2 补全 "and others" 条目的作者信息
  - sde2025: 补全 4 位作者
  - wang2024fkm: 补全 5 位作者
  - liu2024moderntcn: 去掉多余 "and others"（实际仅 2 位作者）
  - lam: 保留（30+ 位作者，前 10 位 + and others 可接受）
- [x] 5.3 补全 article 条目缺失的 volume 和 pages 字段
  - sellam2025maat: 补全 volume=160, pages=110689
  - arXiv preprint 条目无 volume/pages 属于正常
- [x] 5.4 修复年份错误
  - wu2021current: 2021→2023（TKDE 正式发表年份）

## 批次 6：全局格式统一 & 编译验证
- [x] 6.1 全局检查 bib 格式一致性（作者格式、页码格式、缩写句点）
  - 去除 18 个条目中作者名缩写的多余句点（如 J. → J, N. → N, W. → W）
  - 修复 Smith, Jimmy T.H. → T H 的连续缩写
- [x] 6.2 执行完整 LaTeX 编译验证
  - xelatex + bibtex + xelatex × 2 全部通过
  - 输出 103 页 PDF，无 LaTeX Error
  - 无 undefined citations
- [x] 6.3 确认 bib=cite=bbl 数量一致
  - bib entries: 116, bbl entries: 116, unique cite keys: 116 ✅
- [ ] 6.4 最终检查 PDF 中参考文献列表格式（需用户手动确认）


updateAtTime: 2026/4/24 21:53:41

planId: c3301d11-bc85-47b0-834c-d1ce61f83303