---
name: bio-literature-screening-aone
description: 生物医学论文筛选、系统综述检索、纳入排除标准、PRISMA流程和证据表格生成技能。Use this skill when the user wants to screen biology/biomedicine papers, build inclusion/exclusion criteria, conduct systematic/scoping literature review, title/abstract/full-text screening, deduplicate search results, create PRISMA-style flow records, or rank papers for review inclusion.
---

# Bio Literature Screening for Aone

## Purpose

Use this skill after `bio-paper-lookup-aone` has collected candidate papers, or whenever the user asks to screen, filter, deduplicate, rank, or synthesize biology/biomedical papers.

This skill adapts the Scientific Agent Skills literature-review workflow to Aone Copilot and focuses on practical paper screening rather than full manuscript writing.

## When to use

Use this skill for:

- Systematic review, scoping review, or narrative review preparation
- Screening PubMed, bioRxiv, medRxiv, Semantic Scholar, OpenAlex, or 星辰学术 results
- Applying inclusion/exclusion criteria
- Title screening, abstract screening, and full-text screening
- Deduplicating results by DOI, PMID, PMCID, title, or arXiv ID
- Creating PRISMA-style flow summaries
- Generating evidence tables for selected papers

## Workflow

### 1. Define review question

If the user did not provide a clear question, define it with the user or infer cautiously.

For clinical or biomedical questions, prefer PICO:

- **P**: population, disease, species, tissue, cell type
- **I**: intervention, exposure, biomarker, drug, gene/protein, assay, computational method
- **C**: comparator or control
- **O**: outcome, phenotype, endpoint, diagnostic metric

For molecular biology or bioinformatics questions, use:

- organism/species
- gene/protein/pathway/disease/drug
- data modality: genomics, transcriptomics, proteomics, single-cell, imaging, clinical
- task: prediction, mechanism, screening, diagnosis, treatment, validation

### 2. Create search and screening protocol

Record these before screening:

```markdown
## Screening Protocol
- Review question:
- Databases searched:
- Date searched:
- Date range:
- Search strings:
- Inclusion criteria:
- Exclusion criteria:
- Screening stages:
```

### 3. Deduplicate candidates

Deduplicate in this priority order:

1. DOI exact match
2. PMID / PMCID exact match
3. arXiv / bioRxiv / medRxiv DOI or preprint ID
4. normalized title match
5. title + first author + year fuzzy match

When uncertain, keep both and flag as `possible_duplicate`.

### 4. Title screening

Exclude papers that are clearly irrelevant based on title alone.

Typical exclusion reasons:

- wrong disease or organism
- wrong biological entity or pathway
- wrong publication type
- not a paper or not research-related
- outside date range
- not biology/biomedicine relevant

### 5. Abstract screening

Apply inclusion/exclusion criteria using abstract and metadata.

Common inclusion dimensions:

- topic relevance
- study type relevance
- method relevance
- organism/sample relevance
- outcome relevance
- availability of abstract/full text

Common exclusion reasons:

- no original data when original studies are required
- review only when experimental studies are required
- animal/in vitro only when clinical studies are required
- clinical-only when mechanism studies are required
- insufficient biological relevance
- duplicate or superseded preprint

### 6. Full-text screening

When full text is available, assess:

- methods and experimental design
- sample size and cohort/source
- controls and validation
- statistical analysis
- data/code availability
- limitations and conflict of interest

If full text is unavailable, mark as `full_text_unavailable` instead of guessing.

## Output formats

### Screening decision table

```markdown
| ID | Title | Year | Source | Stage | Decision | Reason | Notes |
|---|---|---:|---|---|---|---|
```

Allowed decisions:

- `include`
- `exclude`
- `maybe`
- `duplicate`
- `needs_full_text`

### PRISMA-style summary

```markdown
## PRISMA-style Flow
- Records identified: n =
- Records after deduplication: n =
- Records excluded by title: n =
- Records screened by abstract: n =
- Records excluded by abstract: n =
- Full texts assessed: n =
- Full texts excluded: n =
- Studies included: n =
```

### Evidence extraction table

```markdown
| Paper | Study type | Biological system | Method | Sample size | Key finding | Limitations | Include priority |
|---|---|---|---|---|---|---|---|
```

## Handoff

- Use `bio-paper-lookup-aone` when more candidate papers are needed.
- Use `bio-citation-management-aone` when DOI/PMID/BibTeX cleanup is needed.
- Use `bio-research-quality-aone` to score final candidates by evidence quality and reading priority.
