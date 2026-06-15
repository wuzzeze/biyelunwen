---
name: bio-citation-management-aone
description: 生物医学论文引用管理、DOI/PMID/PMCID/arXiv ID 元数据校验、BibTeX 生成与清洗技能。Use this skill when the user asks to generate BibTeX, convert DOI or PMID to references, clean duplicate citations, verify reference metadata, check bibliography accuracy, format references for biology/biomedical manuscripts, or manage citations from PubMed/Crossref/Semantic Scholar/OpenAlex/arXiv.
---

# Bio Citation Management for Aone

## Purpose

Use this skill to manage citations for biology, biomedical, clinical, genomics, drug-discovery, and life-science writing tasks in Aone Copilot.

It adapts citation-management ideas from Scientific Agent Skills to Aone's available tools. Prefer accurate metadata from authoritative sources over guessed citation fields.

## When to use

Use this skill when the user asks to:

- Convert DOI, PMID, PMCID, arXiv ID, or paper URL to BibTeX
- Generate or clean a `.bib` file
- Deduplicate references
- Verify title, authors, journal, year, DOI, PMID, PMCID
- Check whether references are real and correctly formatted
- Fix broken or empty bibliography entries
- Normalize references for manuscripts, reports, theses, or reviews

## Metadata source priority

Use the most authoritative source available:

1. **PubMed / PMC** for biomedical papers with PMID/PMCID
2. **Crossref** for DOI publisher metadata
3. **Semantic Scholar / OpenAlex** for citation counts and broad metadata
4. **arXiv / bioRxiv / medRxiv** for preprint metadata
5. **Unpaywall** for open access status and PDF links
6. Publisher page when API metadata is incomplete

## Core workflow

### 1. Identify input type

Classify each input as:

- DOI: `10.xxxx/...`
- PMID: integer PubMed ID
- PMCID: `PMC` + digits
- arXiv ID: `YYMM.NNNNN` or `arXiv:...`
- URL: publisher, PubMed, PMC, arXiv, bioRxiv, medRxiv
- Free-text title

### 2. Retrieve and cross-check metadata

For each item, collect:

- title
- authors
- year
- journal or venue
- volume, issue, pages if available
- DOI
- PMID / PMCID if biomedical
- URL
- publication type if relevant

If two sources disagree, prefer PubMed/PMC for biomedical indexing and Crossref for DOI publisher metadata. Report unresolved conflicts.

### 3. Generate BibTeX

Use stable citation keys:

```text
firstauthorYYYYshorttitle
```

Example:

```bibtex
@article{smith2024crisprOffTarget,
  author  = {Smith, A. and Zhang, B.},
  title   = {CRISPR off-target effects in human cells},
  journal = {Nature Biotechnology},
  year    = {2024},
  doi     = {10.xxxx/example}
}
```

For preprints, use `@article` with `journal = {bioRxiv}` or `journal = {medRxiv}` and include DOI if available.

### 4. Clean `.bib` files

When cleaning an existing `.bib`:

- Remove exact duplicate entries
- Merge duplicates by DOI or PMID
- Preserve the most complete metadata
- Keep citation keys stable unless the user asks to rename them
- Remove invalid non-ASCII entries only when they break compilation or the target style cannot render them
- Do not delete entries that may still be cited unless you verify no citation uses them

### 5. Validate references

Check:

- each cited key exists in `.bib`
- each `.bib` entry has required fields
- no empty title/author/journal fields
- DOI format is valid
- biomedical references with PMID/PMCID are consistent
- no Chinese-only entries in English-only LaTeX workflows unless the template supports them

## Aone execution hints

- Use `shell` with `curl` for Crossref, PubMed E-utilities, Semantic Scholar, OpenAlex, or Unpaywall APIs.
- Save long API results to JSON files before parsing.
- Use existing `tbstars-scholar-paper-search` when Alibaba 星辰学术 coverage is useful.
- Use `paper-search-read-download` for arXiv-specific workflows.

## Output templates

### BibTeX generation report

```markdown
## Citation Conversion Summary
- Inputs processed:
- Successful:
- Failed or ambiguous:

## BibTeX
```bibtex
...
```

## Notes
- Metadata conflicts:
- Missing fields:
- Recommended manual checks:
```

### Reference validation table

```markdown
| Key/Input | Status | DOI | PMID/PMCID | Issue | Recommended fix |
|---|---|---|---|---|---|
```

## Handoff

- Use `bio-paper-lookup-aone` to find missing papers.
- Use `bio-literature-screening-aone` to decide whether a citation belongs in a review.
- Use `bio-research-quality-aone` to evaluate whether highly cited or candidate papers are worth prioritizing.
