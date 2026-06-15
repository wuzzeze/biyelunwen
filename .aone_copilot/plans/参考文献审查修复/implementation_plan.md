### 参考文献审查修复 ###
对 reference.bib 进行全面审查修复：更新已正式发表的 arXiv preprint、修正 @article/@inproceedings 类型错误、统一 booktitle 格式、去除重复条目、补充约10篇中文文献。


# 参考文献审查修复

对 `reference.bib` 进行全面审查修复，确保所有引用准确无误，格式统一规范。

> [!CAUTION]
> 核心原则：所有引用必须绝对准确无误，严禁虚假引用。每一条修改都必须有搜索结果支撑。

## Proposed Changes

### 1. 更新已正式发表的 arXiv Preprint（14篇）

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

以下 arXiv preprint 已被正式会议/期刊接收，需更新 BibTeX 类型和出处：

| Key | 原状态 | 正式 Venue | 修改内容 |
|-----|--------|-----------|---------|
| `gu2023mamba` | arXiv | COLM 2024 | `@article` → `@inproceedings`, `journal` → `booktitle={First Conference on Language Modeling}` |
| `kingma2015adam` | arXiv | ICLR 2015 | `@article` → `@inproceedings`, `journal` → `booktitle={International Conference on Learning Representations}` |
| `xu2024fits` | arXiv | ICLR 2024 | `@article` → `@inproceedings`, `journal` → `booktitle={International Conference on Learning Representations}` |
| `chen2024duet` | arXiv | KDD 2025 | **删除此条目**（与 `cheng2025duet` 重复） |
| `qiu2024tfb` | arXiv | PVLDB 2024 | 更新 `journal={Proceedings of the VLDB Endowment}`, 补充 volume/pages |
| `cho2014gru` | arXiv | EMNLP 2014 | `@article` → `@inproceedings`, `journal` → `booktitle={Proceedings of the 2014 Conference on Empirical Methods in Natural Language Processing}` |
| `ahamed2024timemachine` | arXiv | ECAI 2024 | `@article` → `@inproceedings`, `journal` → `booktitle={European Conference on Artificial Intelligence}` |
| `han2024mcformer` | arXiv | IEEE IoT Journal | 更新 `journal={IEEE Internet of Things Journal}`, 补充 volume |
| `zhao2024rethinking` | arXiv | ICLR 2024 | `@article` → `@inproceedings`, `journal` → `booktitle={International Conference on Learning Representations}` |
| `yi2023survey` | arXiv | NeurIPS 2023 | `@article` → `@inproceedings`, `journal` → `booktitle={Advances in Neural Information Processing Systems}` |
| `das2024decoder` | arXiv | ICML 2024 | `@article` → `@inproceedings`, `journal` → `booktitle={International Conference on Machine Learning}` |
| `wang2024smamba` | arXiv | Neurocomputing 2025 | 更新 `journal={Neurocomputing}`, `volume={619}`, `pages={129178}`, `year={2025}` |
| `liu2024kan` | arXiv | ICLR 2025 | `@article` → `@inproceedings`, `journal` → `booktitle={International Conference on Learning Representations}`, `year={2025}` |
| `nie2024channel` | arXiv | CIKM 2024 | `@article` → `@inproceedings`, `journal` → `booktitle={Proceedings of the 33rd ACM International Conference on Information and Knowledge Management}` |

仍为 arXiv 的 8 篇保持不变：`liu2024frednormer`、`wang2024fkm`、`bai2018tcn`、`hu2024timessm`、`peng2024mou`、`an2025fredn`、`wang2024deep`、`patro2024simba`

待确认 3 篇（执行时搜索确认）：`xu2024fourierkan`（CIKM 2025?）、`ansari2024chronos`（TMLR 2024?）、`liu2024taming`

---

### 2. 修正 @article/@inproceedings 类型错误（19篇）

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

以下条目标记为 `@article` 但 `journal` 字段实际是会议名称，需改为 `@inproceedings` + `booktitle`：

| Key | 当前 journal | 正确类型 |
|-----|-------------|---------|
| `hundman2018detecting` | KDD 2018 Proceedings | `@inproceedings` |
| `gu2020hippo` | NeurIPS 2020 | `@inproceedings` |
| `gupta2022diagonal` | NeurIPS 2022 | `@inproceedings` |
| `dao2024mamba2` | ICML 2024 | `@inproceedings` |
| `smith2023s5` | ICLR 2023 | `@inproceedings` |
| `hasani2023liquid` | ICLR 2023 | `@inproceedings` |
| `dong2024timesiam` | ICML 2024 | `@inproceedings` |
| `liu2024timer` | ICML 2024 | `@inproceedings` |
| `jin2024timellm` | ICLR 2024 | `@inproceedings` |
| `chen2024pathformer` | ICLR 2024 | `@inproceedings` |
| `woo2024unified` | ICML 2024 | `@inproceedings` |
| `zhang2024crossgnn` | NeurIPS 2024 | `@inproceedings` |
| `wang2024card` | ICLR 2024 | `@inproceedings` |
| `cao2024tempo` | ICLR 2024 | `@inproceedings` |
| `ekambaram2024ttms` | NeurIPS 2024 | `@inproceedings` |
| `liang2024moderntcn` | ICLR 2024 | **删除**（与 `liu2024moderntcn` 重复） |
| `ilbert2024samformer` | ICML 2024 | `@inproceedings` |
| `gao2024units` | ICML 2024 | `@inproceedings` |
| `goswami2024moment` | ICML 2024 | `@inproceedings` |

> [!IMPORTANT]
> `ulyanov2016instance` 当前是 `@inproceedings` 但 booktitle 是 arXiv 链接，需改为 `@article`。

---

### 3. 统一 booktitle 格式

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

统一为以下标准格式（不带 "Proceedings of the Xth"，不带缩写括号）：

| 会议 | 统一格式 |
|------|---------|
| ICML | `International Conference on Machine Learning` |
| ICLR | `International Conference on Learning Representations` |
| NeurIPS | `Advances in Neural Information Processing Systems` |
| AAAI | `AAAI Conference on Artificial Intelligence` |
| KDD | `ACM SIGKDD Conference on Knowledge Discovery and Data Mining` |
| EMNLP | `Conference on Empirical Methods in Natural Language Processing` |
| IJCAI | `International Joint Conference on Artificial Intelligence` |

需修改的条目：
- `skolr2025`: `Proceedings of the 42nd International Conference on Machine Learning (ICML)` → 统一格式
- KDD 系列（`su2019omnianomaly`, `audibert2020usad`, `li2021interfusion`, `huet2022affiliated`, `yang2023dcdetector`, `sde2025`, `cheng2025duet`）：统一写法
- `freeformer2025`: 去掉 "(IJCAI)"

---

### 4. 去除重复条目（2组）

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

| 保留 | 删除 | 原因 |
|------|------|------|
| `cheng2025duet`（KDD 2025正式版） | `chen2024duet`（arXiv版） | 同一篇论文，保留正式版 |
| `liu2024moderntcn`（@inproceedings） | `liang2024moderntcn`（@article，作者可能有误） | 同一篇论文的重复录入 |

> [!WARNING]
> 删除 `chen2024duet` 后需检查全文 .tex 文件中对该 key 的引用，替换为 `cheng2025duet`。同理 `liang2024moderntcn` 替换为 `liu2024moderntcn`。

---

### 5. 补充中文文献（约9篇）

#### [MODIFY] [reference.bib](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/reference.bib)

在 bib 文件末尾新增以下已验证的中文文献：

| # | Key | 标题 | 期刊 | 年份 | 期刊级别 |
|---|-----|------|------|------|---------|
| 1 | `mao2023deep_ts_survey` | 基于深度学习的时间序列预测方法综述 | 微电子学与计算机 | 2023 | 科技核心 |
| 2 | `liang2023deep_ts_forecast` | 深度学习应用于时序预测研究综述 | 计算机科学与探索 | 2023 | 核心/EI |
| 3 | `pan2025deep_ts_forecast` | 基于深度学习的时间序列预测方法综述 | 南京航空航天大学学报 | 2025 | 科技核心 |
| 4 | `chen2025ts_anomaly_survey` | 时间序列异常检测综述 | 北京交通大学学报 | 2025 | 核心 |
| 5 | `wu2024industrial_ts_anomaly` | 面向工业传感网络的时间序列异常检测综述 | 网络与信息安全学报 | 2024 | 科技核心 |
| 6 | `ren2024ts_classification_survey` | 基于深度学习的时间序列分类研究综述 | 电子与信息学报 | 2024 | 核心/EI |
| 7 | `liu2021spatiotemporal_survey` | 深度学习在时空序列预测中的应用综述 | 北京工业大学学报 | 2021 | 核心 |
| 8 | `chen2024signal_decomposition` | 一元及多元信号分解发展历程与展望 | 自动化学报 | 2024 | 顶级中文 |
| 9 | `li2025fdtcn_ts_forecast` | 融合时序卷积网络与傅里叶分解的时序预测模型 | 华东理工大学学报 | 2025 | 科技核心 |

> [!NOTE]
> 不建议引用文献9（汉斯出版社开放获取期刊），级别过低。以上9篇全部来自正规期刊。

---

### 6. 在论文正文中引用新增中文文献

#### [MODIFY] [chapter1.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter1.tex)
#### [MODIFY] [chapter2.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter2.tex)

在第一章文献综述和第二章理论基础的合适位置插入中文文献引用。具体位置在执行时确定。

---

### 7. 修复 tex 文件中对删除条目的引用

#### [MODIFY] [chapter2.tex](file:///Users/wuziao/PycharmProjects/SAMBA/SEUThesisLatexTemplate-master/chapters/chapter2.tex)

- 将所有 `\cite{chen2024duet,cheng2025duet}` 中的 `chen2024duet,` 去掉
- 将所有 `\cite{liang2024moderntcn}` 替换为 `\cite{liu2024moderntcn}`

---

### 8. 编译验证

执行 xelatex + bibtex 三遍编译，检查：
- 无 undefined citation 警告
- 参考文献列表中 @inproceedings 条目是否正确显示 `[C]` 文献类型标识
- 中文文献是否正确渲染

## Verification Plan

### Automated Tests
- `xelatex -interaction=nonstopmode main.tex` + `bibtex main` + `xelatex` × 2
- `grep -c 'undefined' main.log` 检查未定义引用
- `grep -c 'arXiv preprint' main.bbl` 检查仍标记为 arXiv 的条目数量是否符合预期（应为 8 篇）

### Manual Verification
- 用户检查编译后 PDF 的参考文献列表，确认格式正确


updateAtTime: 2026/4/24 11:33:01

planId: ec7208ff-81c3-4fcb-903e-5edcabc02361