### 集成生物论文检索筛选科研Skills到Aone ###
将已安装在 .claude/skills 下的 Scientific Agent Skills 中与生物方向论文搜索、筛选、引用管理最相关的子 skill，集成为 Aone Copilot 可识别的 .aone_copilot/skills 独立 skill，并避免全量搬运 133 个 skill 造成触发混乱。

# 集成生物论文检索筛选科研技能到 Aone

## User Review Required

> [!IMPORTANT]
> 不建议全量集成 `scientific-agent-skills` 的 133 个 skill。该仓库 README 也建议只安装实际需要的 skill。全量搬运会造成触发混乱、上下文膨胀，并且部分 skill 需要外部 API Key 或 MCP 服务。

> [!IMPORTANT]
> 本计划默认集成到项目级 Aone skill 目录：`/Users/wuziao/PycharmProjects/SAMBA/.aone_copilot/skills/`。这样只影响当前 `SAMBA` 项目，不污染全局 Aone 环境。

## Proposed Changes

### Aone Skill 目录

在 `/Users/wuziao/PycharmProjects/SAMBA/.aone_copilot/skills/` 下新增若干独立 skill 目录，每个目录包含 Aone 可识别的 `SKILL.md`。

#### [NEW] bio-paper-lookup-aone/SKILL.md
来源：`/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/paper-lookup/SKILL.md`

用途：生物医学论文搜索主入口。

保留并适配这些能力：
- PubMed / PMC
- bioRxiv / medRxiv
- Semantic Scholar / OpenAlex
- Crossref / Unpaywall / CORE
- DOI / PMID / PMCID 查询
- 开放获取 PDF 链接查找

触发场景：
- “找生物方向论文”
- “PubMed 搜一下”
- “筛 CRISPR 相关论文”
- “查 DOI / PMID”
- “找 open access PDF”

#### [NEW] bio-literature-screening-aone/SKILL.md
来源：`/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/literature-review/SKILL.md`

用途：论文筛选和综述流程。

保留并适配这些能力：
- PICO / 研究问题拆解
- 检索式设计
- 纳入 / 排除标准
- 标题筛选、摘要筛选、全文筛选
- 去重策略
- PRISMA 风格流程记录
- 证据表格输出

触发场景：
- “帮我筛选这些论文”
- “做系统综述检索”
- “按纳入排除标准筛文献”
- “给我做 PRISMA 流程”

#### [NEW] bio-citation-management-aone/SKILL.md
来源：`/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/citation-management/SKILL.md`

用途：引用信息校验和 BibTeX 管理。

保留并适配这些能力：
- DOI / PMID / arXiv ID 转 BibTeX
- Crossref / PubMed 元数据校验
- BibTeX 去重、清洗、格式统一
- 参考文献准确性检查

触发场景：
- “生成 bib”
- “检查参考文献”
- “DOI 转 BibTeX”
- “清理重复引用”

#### [NEW] bio-database-lookup-aone/SKILL.md
来源：`/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/database-lookup/SKILL.md`

用途：论文筛选时查基因、蛋白、疾病、药物、通路、临床试验等背景数据库。

重点保留生物相关数据库：
- NCBI Gene / GEO / SRA / dbSNP
- UniProt / STRING / BioGRID / PDB / AlphaFold
- Reactome / KEGG / Gene Ontology
- ClinVar / OMIM / GWAS Catalog / Open Targets
- ChEMBL / PubChem / DrugBank / BindingDB
- ClinicalTrials.gov

触发场景：
- “查这个基因/蛋白/疾病/药物背景”
- “这个靶点有哪些通路”
- “查临床试验”
- “查 ClinVar / UniProt / KEGG”

#### [NEW] bio-research-quality-aone/SKILL.md
来源：组合适配以下 skill：
- `/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/scholar-evaluation/SKILL.md`
- `/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/peer-review/SKILL.md`
- `/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/scientific-critical-thinking/SKILL.md`

用途：对检索到的生物论文进行质量筛选。

评分维度：
- 主题相关性
- 研究类型和证据等级
- 样本量与实验设计
- 方法可靠性
- 统计分析充分性
- 可重复性
- 期刊 / 会议 / 预印本类型
- 引用影响力
- 是否值得精读 / 纳入

触发场景：
- “帮我筛出最值得读的论文”
- “给这些论文打分排序”
- “判断哪些文献质量高”
- “做纳入排除理由”

### 可选但不默认集成

#### bgpt-paper-search
来源：`/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/bgpt-paper-search/SKILL.md`

原因：它依赖 BGPT MCP 远程服务。当前 Aone 工具列表中没有 BGPT MCP 工具，直接搬运后无法稳定执行。计划中只在 `bio-paper-lookup-aone` 中记录为可选增强，不作为默认可用能力。

#### research-lookup
来源：`/Users/wuziao/PycharmProjects/SAMBA/.claude/skills/scientific-agent-skills/scientific-skills/research-lookup/SKILL.md`

原因：需要 `PARALLEL_API_KEY` / `OPENROUTER_API_KEY`。当前环境未确认这些 key。计划中只保留其“当前研究调研”的策略，不默认承诺可调用对应 API。

#### biopython / bioservices / gget
原因：它们更偏向生物信息学数据处理和数据库查询，不是论文搜索筛选主流程。计划中把它们的必要部分整合进 `bio-database-lookup-aone`，不单独注册，避免 skill 数量过多。

## Verification Plan

### Automated Tests

执行以下命令确认 Aone skill 目录结构正确：

```bash
find /Users/wuziao/PycharmProjects/SAMBA/.aone_copilot/skills -maxdepth 2 -name SKILL.md | sort
```

检查新增 skill 的 YAML frontmatter：

```bash
python3 - <<'PY'
from pathlib import Path
base = Path('/Users/wuziao/PycharmProjects/SAMBA/.aone_copilot/skills')
for p in sorted(base.glob('bio-*/SKILL.md')):
    text = p.read_text(encoding='utf-8')
    assert text.startswith('---'), p
    assert 'name:' in text.split('---', 2)[1], p
    assert 'description:' in text.split('---', 2)[1], p
    print('OK', p)
PY
```

### Manual Verification

用这些提示词检查触发预期：
- “帮我找 PubMed 上关于 CRISPR off-target effects 的近五年论文，并按质量筛选。”
- “给这些 DOI 生成 BibTeX，并去重。”
- “按照纳入排除标准筛选这些生物医学论文。”
- “查一下 TP53 在 ClinVar、UniProt、Reactome 中的背景信息。”

确认这些请求会优先使用新的 Aone skill，而不是错误指向 `.claude/skills/scientific-agent-skills/SKILL.md`。

updateAtTime: 2026/5/9 16:51:03

planId: 