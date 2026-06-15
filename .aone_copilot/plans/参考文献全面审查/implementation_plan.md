### 参考文献全面审查 ###
逐一验证 117 篇参考文献的存在真实性、信息准确性、正文引用位置正确性和 bib 格式正确性，分 6 批次执行

# 参考文献全面审查

## 背景

论文共 117 篇参考文献（70 inproceedings + 46 article + 1 book），分布在 chapter1（67 unique）、chapter2（69 unique）、chapter3（16 unique）、chapter4（14 unique）。

### 已知问题概览

| 问题类型 | 数量 | 说明 |
|:---------|:-----|:-----|
| arXiv preprint（缺 volume/pages） | 14 | 需检查是否已正式发表，更新 venue |
| article 缺 pages/volume | 17 | 含上述 14 篇 preprint |
| 作者使用 "and others" | 11 | 需补全前 3 位作者姓名 |
| inproceedings 缺 booktitle | 0 | 暂无 |

## 审查维度

### 维度 1：存在真实性
- 通过 arXiv paper-search 和 tbstars-scholar-paper-search skill 或 web_search 验证每篇论文确实存在
- 检查标题、作者是否与原始来源一致
- 对于高风险条目（2025 年新文献、非顶会/顶刊）重点验证

### 维度 2：信息准确性
- 标题是否与原始论文完全一致
- 作者列表是否正确（至少前 3 位）
- 年份是否正确
- 发表 venue（journal/booktitle）是否正确
- arXiv preprint 是否已正式发表（需更新为正式 venue）

### 维度 3：正文引用位置正确性
- 每篇文献在正文中被引用的位置是否合理
- 引用时对该文献的描述是否与文献实际内容一致
- 检查是否有张冠李戴（引用 A 的内容描述的是 B）

### 维度 4：bib 格式正确性（依据东南大学格式规定）
- 作者格式：姓前名后，3 位以上只列前 3 位加 "et al"
- 外文缩写句点：缩写的实心句点 "." 一律略去
- 页码：起止页码间用 "-" 相隔，不可省略
- article 必填字段：author, title, journal, year, volume, pages
- inproceedings 必填字段：author, title, booktitle, year
- 禁止使用 "and others"，应改为 "et al" 或补全作者列表

---

## Proposed Changes

### 批次划分

将 117 篇文献按章节和类型分为 6 个批次：

#### 批次 1：Chapter 1 独有文献（约 20 篇）
仅在 chapter1 中引用、不在其他章节出现的文献。

#### 批次 2：Chapter 2 独有文献（约 22 篇）
仅在 chapter2 中引用、不在其他章节出现的文献。

#### 批次 3：Chapter 1 & 2 共有文献（约 47 篇）
同时在 chapter1 和 chapter2 中引用的文献。

#### 批次 4：Chapter 3 & 4 独有文献（约 15 篇）
仅在 chapter3 或 chapter4 中引用、不在 chapter1/2 出现的文献。

#### 批次 5：已知问题修复
- 14 篇 arXiv preprint 检查是否已正式发表
- 11 篇 "and others" 作者补全
- 17 篇缺 pages/volume 的 article 补全信息

#### 批次 6：全局格式统一 & 编译验证
- 统一检查外文缩写句点
- 统一检查页码格式
- 执行完整 LaTeX 编译验证

> [!IMPORTANT]
> 每个批次使用 sub agent 并行验证（最多 5 个），每个 sub agent 负责一组文献。验证方式：
> - 2025 年文献 + 非顶会/顶刊：使用 paper-search skill 或 web_search 验证真实性
> - 顶会/顶刊经典文献（NeurIPS/ICML/ICLR/AAAI/KDD 等）：通过 web_search 快速确认
> - arXiv preprint：检查是否已被正式会议/期刊接收
> - 正文描述：对照原始论文 abstract 检查描述是否准确

> [!WARNING]
> 由于论文数量大（117 篇），完整验证需要多个 session。每个 session 完成 1-2 个批次后进行 checkpoint，确保进度可追溯。

---

## Verification Plan

### Automated Tests
1. 每个批次修复后执行 `xelatex` + `bibtex` + `xelatex` × 2 编译验证
2. 检查编译日志中无 `Citation undefined`
3. 确认 bib 条目数 = 正文引用数 = bbl 条目数
4. 使用 `grep` 检查修复后的 bib 中不再有 "and others"
5. 使用脚本检查所有 article 条目是否包含 volume 和 pages

### Manual Verification
- 用户抽检 PDF 中参考文献列表的格式是否符合东南大学规定


updateAtTime: 2026/4/24 21:53:41

planId: c3301d11-bc85-47b0-834c-d1ce61f83303