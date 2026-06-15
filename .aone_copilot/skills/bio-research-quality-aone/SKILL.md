---
name: bio-research-quality-aone
description: 生物医学论文质量评价、证据等级判断、精读优先级排序和纳入排除理由生成技能。Use this skill when the user asks to evaluate biology/biomedicine papers, score paper quality, rank papers worth reading, assess evidence strength, identify bias/confounders, review methodology/statistics/reproducibility, or decide which papers should be included in a literature review.
---

# Bio Research Quality for Aone

## Purpose

Use this skill to evaluate and rank biology, biomedical, clinical, genomics, drug-discovery, and life-science papers after retrieval or during screening.

This skill combines practical ideas from scholar evaluation, peer review, and scientific critical thinking, adapted for Aone Copilot and literature triage.

## When to use

Use this skill when the user asks to:

- 筛出最值得读的论文
- 给候选论文打分排序
- 判断哪些文献质量高
- 生成纳入/排除理由
- 评价实验设计、统计分析、偏倚风险、可重复性
- 判断综述、临床试验、机制实验、组学分析或生信论文是否可靠

## Quality dimensions

Score each paper on a 1-5 scale where helpful:

1. **Topic relevance**
   - Directly addresses the user’s biological question
   - Correct disease, organism, cell type, gene/protein, pathway, drug, or method

2. **Study type and evidence level**
   - Clinical guideline / systematic review / meta-analysis
   - Randomized controlled trial
   - Cohort or case-control study
   - Animal or cell experiment
   - Computational or bioinformatics analysis
   - Review, perspective, protocol, preprint

3. **Sample size and design**
   - Adequate sample size or power analysis
   - Proper controls, randomization, blinding when applicable
   - Representative cohort or appropriate biological model
   - Clear inclusion/exclusion criteria

4. **Method reliability**
   - Validated assays or accepted computational pipelines
   - Appropriate controls and replication
   - Clear protocol, software, parameters, and version reporting
   - Independent validation dataset or experimental validation

5. **Statistical rigor**
   - Appropriate statistical tests
   - Effect sizes and confidence intervals where relevant
   - Multiple testing correction for omics/high-throughput studies
   - Handling of missing data and confounders

6. **Bias and confounding**
   - Selection bias
   - Measurement bias
   - Batch effects
   - Publication bias
   - Confounding variables
   - Overfitting or leakage in ML/bioinformatics work

7. **Reproducibility and transparency**
   - Data availability
   - Code availability
   - Protocol details
   - Preregistration for clinical studies
   - Reagent/antibody/model identifiers

8. **Impact and credibility**
   - Journal or venue credibility
   - Citation influence, if available
   - Author/lab/domain credibility without over-weighting prestige
   - Whether findings are replicated or supported by other studies

## Paper-type specific checks

### Clinical studies

Check:

- trial registration
- randomization and allocation concealment
- blinding
- endpoint definition
- sample size / power
- adverse events
- follow-up duration
- intention-to-treat analysis

### Systematic reviews and meta-analyses

Check:

- PRISMA-style reporting
- database coverage
- search strategy transparency
- risk-of-bias assessment
- heterogeneity analysis
- publication bias assessment

### Omics and bioinformatics papers

Check:

- dataset source and cohort size
- train/test split and external validation
- batch correction
- multiple testing correction
- biological interpretation validation
- code/data availability
- risk of data leakage

### Mechanistic biology papers

Check:

- appropriate model system
- loss/gain-of-function evidence
- rescue experiments
- orthogonal validation
- reagent validation
- biological and technical replicates

### Preprints

Do not exclude solely because a paper is a preprint, but mark:

- not peer-reviewed
- later published version if found
- whether conclusions require extra caution

## Scoring rubric

```markdown
| Score | Meaning |
|---:|---|
| 5 | High-quality, directly relevant, strong methods, should read/include |
| 4 | Good quality, relevant, minor limitations |
| 3 | Moderately useful, has important caveats |
| 2 | Weak relevance or notable methodological limitations |
| 1 | Low relevance or serious flaws; generally exclude |
```

Recommended final priority:

- **Must read / include**: score 4.5-5 or essential background
- **Read if time**: score 3.5-4
- **Maybe / context only**: score 2.5-3
- **Exclude**: score below 2.5 or fails required criteria

## Output templates

### Paper ranking table

```markdown
| Rank | Paper | Year | Study type | Relevance | Quality | Key strengths | Key limitations | Decision |
|---:|---|---:|---|---:|---:|---|---|---|
```

### Detailed quality assessment

```markdown
## Quality Assessment: [Paper Title]

- **Relevance**: /5
- **Evidence level**: /5
- **Method rigor**: /5
- **Statistical rigor**: /5
- **Reproducibility**: /5
- **Overall priority**: Must read / Read if time / Maybe / Exclude

### Strengths
- 

### Limitations / Bias risks
- 

### Inclusion decision
- Decision:
- Reason:
```

### Batch screening summary

```markdown
## Screening Recommendation
- Must read/include:
- Read if time:
- Maybe/context only:
- Exclude:

## Main evidence gaps
- 

## Next search needed
- 
```

## Handoff

- Use `bio-paper-lookup-aone` if higher-quality or more recent papers are needed.
- Use `bio-literature-screening-aone` if formal title/abstract/full-text screening records are needed.
- Use `bio-citation-management-aone` to convert included papers into clean references.
- Use `bio-database-lookup-aone` to verify biological entities and background evidence.
