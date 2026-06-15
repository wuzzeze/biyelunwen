### 花青素F3H文献检索下载 ###
检索并下载与花青素合成关键酶基因、底物、烟草瞬时过表达验证、F3'H 体外酶活检测相关的高质量文献；按年份、期刊影响力、实验步骤可复现性和相关性进行筛选排序。

# 花青素合成关键酶与 F3'H 酶活文献检索下载

## User Review Required

> [!IMPORTANT]
> 默认只下载合法开放获取 PDF、PMC 全文 PDF、期刊官网公开 PDF 或作者开放版本。不绕过出版社权限限制。

> [!IMPORTANT]
> 若用户未指定目标植物物种，默认做跨植物广义检索，重点关注花青素通路中 F3'H/F3'5'H、DFR、ANS、UFGT、MYB/bHLH 调控因子及其在烟草瞬时表达体系中的功能验证。

## Proposed Changes

### 文献检索与筛选工作区

#### [NEW] anthocyanin_f3h_literature/
在仓库根目录创建文献检索工作区，用于保存检索结果、PDF 和筛选报告。

#### [NEW] search_results/
保存各数据库原始检索结果 JSON/HTML：
- PubMed / PMC
- Semantic Scholar / OpenAlex
- Crossref / Unpaywall
- Google/Web 检索补充结果

#### [NEW] pdfs/
保存可合法下载的 PDF，文件名采用：
`年份_第一作者_短标题.pdf`

#### [NEW] screening_report.md
输出最终筛选报告，包含：
- 检索式与数据库
- 候选文献表
- 纳入/排除理由
- 质量评分
- 下载状态
- 推荐精读顺序

#### [NEW] references.bib
对最终推荐文献生成 BibTeX。

---

### 检索策略

使用以下关键词组合检索：

```text
anthocyanin biosynthesis key enzyme gene substrate
flavonoid 3'-hydroxylase F3'H anthocyanin substrate enzyme activity
F3'H in vitro enzyme assay anthocyanin plant
Nicotiana benthamiana transient overexpression anthocyanin biosynthesis
agroinfiltration tobacco transient expression anthocyanin pathway
flavonoid 3'-hydroxylase substrate dihydrokaempferol naringenin eriodictyol
```

初步已发现的重点候选方向：
- `A transient expression tool box for anthocyanin biosynthesis in Nicotiana benthamiana`，PMC 可访问，直接匹配烟草瞬时表达体系。
- `Tartary buckwheat FtF3'H1 as a metabolic branch switch...`，PubMed PMID: `36092410`，匹配 F3'H、过表达、花青素积累。
- `The B-ring hydroxylation pattern of anthocyanins can be determined through activity of the flavonoid 3'-hydroxylase...`，匹配 F3'H 底物/酶活机制，年份较早但机制相关。

---

### 筛选标准

#### 纳入标准
- 主题涉及花青素或黄酮通路关键酶基因。
- 优先包含 F3'H / F3'5'H / F3H / DFR / ANS / UFGT 等结构基因。
- 包含明确底物或代谢产物检测。
- 包含烟草瞬时表达、农杆菌注射、过表达验证，或可作为方法参考。
- 包含体外酶活检测、底物反应、HPLC/LC-MS/UPLC-MS 等可复现实验步骤。
- 近 5 年优先；若经典机制文献不可替代，可保留较早高质量文献。
- 期刊质量、引用影响、实验完整性较高。

#### 排除标准
- 仅转录组相关、无功能验证。
- 仅调控因子表达分析、无关键酶或底物证据。
- 无摘要、无 DOI、无法核验来源。
- 实验方法描述过于粗略，不利于复现。
- 与 F3'H、花青素或烟草过表达体系关系弱。

---

### 质量评价维度

每篇文献按 1-5 分评估：
- 主题相关性
- 年份新近程度
- 期刊/影响力
- 是否有烟草瞬时表达或过表达验证
- 是否有 F3'H 体外酶活或底物检测
- 实验步骤是否详细可复现
- 数据质量和统计可靠性
- 是否值得下载和精读

## Verification Plan

### Automated Tests

执行以下检查：

```bash
find /Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature -maxdepth 2 -type f | sort
```

检查 PDF 数量和报告文件：

```bash
test -f /Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature/screening_report.md
test -f /Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature/references.bib
find /Users/wuziao/PycharmProjects/SAMBA/anthocyanin_f3h_literature/pdfs -type f -name '*.pdf' | wc -l
```

### Manual Verification

用户检查：
- PDF 是否可打开。
- 报告中是否明确标注每篇文献是否含烟草注射过表达、F3'H 体外酶活、底物检测。
- 推荐精读文献是否符合“高影响因子、年份新、质量高、步骤可复现”的要求。

updateAtTime: 2026/5/9 16:58:20

planId: 